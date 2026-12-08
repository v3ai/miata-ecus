#!/usr/bin/env python3
"""Cross-check the firmware pin map against the daughterboard design.

Reads the MCU pin -> net map from scripts/design.py, then checks
  - every MIATA_* define in firmware/board/miata_pins.h,
  - the LED and wideband-link pins used in board_configuration.cpp / wideband_uart_flash.cpp / board.mk,
  - every pin in firmware/board/connectors/daughterboard.yaml (against the J1/J2 header nets too),
and exits non-zero on any mismatch.

usage: firmware/tools/check_pins.py   (from anywhere in the repo)
"""
import os
import re
import sys

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCRIPTS = os.path.join(ROOT, 'scripts')
BOARD = os.path.join(ROOT, 'firmware', 'board')

# design.py builds the whole netlist on import; it only needs its own folder on the path
sys.path.insert(0, SCRIPTS)
cwd = os.getcwd()
os.chdir(SCRIPTS)
import design  # noqa: E402
os.chdir(cwd)

pins = {int(n): name for n, name in
        (line.split(':') for line in open(os.path.join(SCRIPTS, 'stm32f407v_lqfp100_pins.txt')).read().split())}
port_net = {pins[int(p)]: net for p, net in design.mcu.items()}      # 'PB7' -> 'INJ1_CTL'
ADC = {**{f'EFI_ADC_{i}': f'PA{i}' for i in range(8)}, 'EFI_ADC_8': 'PB0', 'EFI_ADC_9': 'PB1',
       **{f'EFI_ADC_{10 + i}': f'PC{i}' for i in range(6)}}

errors = []


def port_of(token):
    """'Gpio::B7' / 'B7' / 'EFI_ADC_4' -> 'PB7' / 'PA4'."""
    token = token.strip()
    if token.startswith('EFI_ADC_'):
        return ADC[token]
    token = token.replace('Gpio::', '')
    return 'P' + token


def expect(where, token, nets):
    port = port_of(token)
    net = port_net.get(port)
    if net not in nets:
        errors.append(f'{where}: {token} is {port} = {net!r} on the board, expected one of {sorted(nets)}')


# --- miata_pins.h defines -----------------------------------------------------------------------------------------
DEFINES = {
    'IGN1': 'IGN1_CTL', 'IGN2': 'IGN2_CTL', 'IGN3': 'IGN3_CTL', 'IGN4': 'IGN4_CTL',
    'INJ1': 'INJ1_CTL', 'INJ2': 'INJ2_CTL', 'INJ3': 'INJ3_CTL', 'INJ4': 'INJ4_CTL',
    'IACV': 'IACV_CTL', 'VVT': 'VVT_CTL', 'BOOST': 'BOOST_CTL', 'ALT': 'ALT_CTL',
    'FP': 'FP_CTL', 'MAINRLY': 'MAINRLY_CTL', 'AC': 'AC_CTL', 'FAN': 'FAN_CTL', 'CEL': 'CEL_CTL',
    'TACH': 'TACH_CTL', 'LS7': 'LS7_CTL', 'DRV_EN': 'DRV_EN_N',
    'HALL1': 'HALL1', 'HALL2': 'HALL2', 'SW1': 'SW1', 'SW2': 'SW2', 'SW3': 'SW3',
    'IN_VBATT': 'AN_VBATT', 'IN_VIGN': 'AN_VIGN', 'IN_TPS': 'AN_TPS', 'IN_MAP': 'AN_MAP', 'IN_CLT': 'AN_CLT',
    'IN_IAT': 'AN_IAT', 'IN_AFR': 'AN_AFR', 'IN_AUX1': 'AN_AUX1', 'IN_AUX2': 'AN_AUX2', 'IN_AUX3': 'AN_AUX3',
    # rev 0.10
    'FLEX': 'FLEX_M', 'N2O_ARM': 'N2O_ARM_M',
    'SD_SCK': 'SD_SCK', 'SD_MISO': 'SD_MISO', 'SD_MOSI': 'SD_MOSI', 'SD_CS': 'SD_CS',
}
cfg = open(os.path.join(BOARD, 'board_configuration.cpp')).read() + open(os.path.join(BOARD, 'miata_board.cpp')).read()
found = dict(re.findall(r'^#define MIATA_(\w+)\s+(\S+)', open(os.path.join(BOARD, 'miata_pins.h')).read(), re.M))
for name, net in DEFINES.items():
    if name not in found:
        errors.append(f'miata_pins.h: MIATA_{name} missing')
    else:
        expect(f'MIATA_{name}', found[name], {net})
for name in found:
    if name not in DEFINES:
        errors.append(f'miata_pins.h: MIATA_{name} is not checked by check_pins.py')

# LEDs, CAN, wideband link
leds = dict(re.findall(r'Gpio get(\w+)LedPin\(\) \{\s+return (Gpio::\w+);', cfg))
for led, net in (('Running', 'LED_RUN'), ('Comms', 'LED_COMM'), ('Warning', 'LED_WARN')):
    expect(f'get{led}LedPin', leds.get(led, 'Gpio::??'), {net})
mk = open(os.path.join(BOARD, 'board.mk')).read()
expect('LED_CRITICAL_ERROR_BRAIN_PIN', re.search(r'LED_CRITICAL_ERROR_BRAIN_PIN=(Gpio::\w+)', mk).group(1), {'LED_ERR'})
# PB12/PB13 are the STM32's CAN2 pins, configured as rusEFI's first bus (canTxPin/canRxPin)
expect('canTxPin', re.search(r'canTxPin = (Gpio::\w+)', cfg).group(1), {'CAN_TX'})
expect('canRxPin', re.search(r'canRxPin = (Gpio::\w+)', cfg).group(1), {'CAN_RX'})
wbo = open(os.path.join(BOARD, 'wideband_uart_flash.cpp')).read()
for label, net in (('WBO BOOT0', 'WB_BOOT0'), ('WBO NRST', 'WB_NRST'), ('WBO prog TX', 'WB_PROG_TX'),
                   ('WBO prog RX', 'WB_PROG_RX')):
    expect(label, re.search(r'efiSetPadMode\("' + label + r'", (Gpio::\w+)', wbo).group(1), {net})
for pad, net in (('10', 'WB_BOOT0'), ('11', 'WB_NRST'), ('8', 'WB_PROG_TX'), ('9', 'WB_PROG_RX')):
    if not re.search(r'GPIOD, ' + pad + r'\b', wbo):
        errors.append(f'wideband_uart_flash.cpp: GPIOD pad {pad} ({net}) not used')
expect('knock_config.h', re.search(r'KNOCK_PIN_CH1 (Gpio::\w+)', open(os.path.join(BOARD, 'knock_config.h')).read()).group(1),
       {'AN_KNOCK'})

# --- connector yaml: MCU pin and daughterboard header net ------------------------------------------------------
HEADER_NET = {  # header net -> MCU net it is conditioned into
    'OUT_IGN1': 'IGN1_CTL', 'OUT_IGN2': 'IGN2_CTL', 'OUT_IGN3': 'IGN3_CTL', 'OUT_IGN4': 'IGN4_CTL',
    'IN_KNOCK': 'AN_KNOCK', 'IN_HALL1': 'HALL1', 'IN_HALL2': 'HALL2', 'IN_SW1': 'SW1', 'IN_SW2': 'SW2', 'IN_SW3': 'SW3',
    'VR1_P': 'VR1_OUT', 'VR2_P': 'VR2_OUT', 'IN_FLEX': 'FLEX_M', 'IN_N2O': 'N2O_ARM_M',
}
y = yaml.safe_load(open(os.path.join(BOARD, 'connectors', 'daughterboard.yaml')))
for p in y['pins']:
    ids = p['id'] if isinstance(p['id'], list) else [p['id']]
    ports = {port_of(i) for i in ids}
    if len(ports) != 1:
        errors.append(f'yaml {p["pin"]}: ids {ids} name different MCU pins')
        continue
    port = ports.pop()
    if 'pin' not in p:  # on-board signal, no header pin
        continue
    hdr, num = p['pin'].split('-')
    hnet = (design.J1 if hdr == 'J1' else design.J2)[int(num)]
    if hnet in HEADER_NET:
        want = HEADER_NET[hnet]
    elif hnet.startswith('OUT_'):
        want = hnet[len('OUT_'):] + '_CTL'
    else:
        want = 'AN_' + hnet[len('IN_'):]
    if port_net.get(port) != want:
        errors.append(f'yaml {p["pin"]} ({hnet}): {port} = {port_net.get(port)!r}, expected {want!r}')

# TunerStudio year buttons: each sets its own engine type through TS_SET_ENGINE_TYPE, and miataApplyYearPreset has a
# case for it. rusEFI re-applies the preset from the stored engine type alone (firmware update that changes the
# settings layout, resetconfig), so two years sharing a type, or a year chosen by a board action, would come back as
# the other year after such a reset.
YEAR_TYPES = {'1989-93': 'MAZDA_MIATA_NA6', '1994-95': 'MAZDA_MIATA_NA94', '1996-97': 'MAZDA_MIATA_NA96',
              '1999-2000': 'MAZDA_MIATA_NB1', '2001-02': 'MIATA_NB2_2001_02', '2003-05': 'MAZDA_MIATA_NB2'}
board_h = open(os.path.join(BOARD, 'miata_board.h')).read()
m = re.search(r'constexpr engine_type_e MIATA_NB2_2001_02 = engine_type_e::(\w+);', board_h)
alias = {'MIATA_NB2_2001_02': m.group(1)} if m else {}
if not m:
    errors.append('miata_board.h: MIATA_NB2_2001_02 not found')
commands = dict(re.findall(r'^(\w+)\s*=\s*"[^"\n]*TS_SET_ENGINE_TYPE_16_hex@@@@engine_type_e_(\w+)_16_hex@@"', open(
    os.path.join(BOARD, 'board_commands.ini')).read(), re.M))
buttons = re.findall(r'^commandButton\s*=\s*"([^"]+)",\s*(\w+)', open(
    os.path.join(BOARD, 'board_popular_vehicles.ini')).read(), re.M)
preset = open(os.path.join(BOARD, 'miata_board.cpp')).read()
seen = {}
for year, name in YEAR_TYPES.items():
    hits = [(label, cmd) for label, cmd in buttons if label.startswith(year + ' ')]
    if len(hits) != 1:
        errors.append(f'board_popular_vehicles.ini: {len(hits)} buttons for {year}')
        continue
    label, cmd = hits[0]
    sent = commands.get(cmd)
    if sent != alias.get(name, name):
        errors.append(f'{label}: {cmd} sets engine type {sent}, expected {alias.get(name, name)} ({name})')
    if sent in seen:
        errors.append(f'{label}: engine type {sent} is also {seen[sent]}\'s, so a reset cannot tell them apart')
    seen[sent] = year
    if not re.search(r'case (?:engine_type_e::)?%s:' % name, preset):
        errors.append(f'miata_board.cpp: miataApplyYearPreset has no case {name} ({year})')

if errors:
    print('\n'.join(errors))
    sys.exit(1)
print(f'pins OK: {len(found)} defines, {len(y["pins"])} connector entries, LEDs, CAN, knock and wideband link match design.py; '
      f'{len(YEAR_TYPES)} year buttons, each its own engine type')
