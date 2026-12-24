/**
 * @file miata_board.h
 * @brief Board configuration hooks for the miata-ecus board. Kept apart from board_configuration.cpp so that the
 * unit tests (firmware/board/tests) can run exactly this code inside rusEFI's engine simulator.
 */

#pragma once

#include "rusefi_types.h"
#include "engine_configuration.h"

float miataGetThermistorSupplyVoltage(adc_channel_e channel);
// Facts of the PCB, re-applied after every tune load and TunerStudio write.
void miataBoardConfigOverrides();
// Defaults for a fresh tune, before the year preset.
void miataBoardDefaultConfiguration();
/**
 * Engine type of the 2001-02 NB2 preset (no ignition sense on 4S, no main-relay control on 3H). 2003-05 is
 * MAZDA_MIATA_NB2. The two need different stored engine types because rusEFI re-applies the year preset from the
 * stored type alone: on boot after a firmware update that changes the settings layout ("preserving engine type") and
 * on the console's resetconfig / rewriteconfig. A 2001-02 car stored as MAZDA_MIATA_NB2 would come back with ignition
 * sense on its unwired 4S, read "key off" and get no fuel or spark.
 *
 * rusEFI has no Miata NB2 2001-02 type, so this borrows a slot it reserves as unused. Requirements:
 *  - it reaches custom_board_applyUnknownType on this board: rusEFI handles UNUSED42 only under HW_PROTEUS;
 *  - it fits TunerStudio's engineType field, bits [0:6] (TunerStudio shows it as "UNUSED42");
 *  - if rusEFI renames or reuses the slot, this stops compiling: check the new meaning before picking another one.
 */
constexpr engine_type_e MIATA_NB2_2001_02 = engine_type_e::UNUSED42;
static_assert(static_cast<int>(MIATA_NB2_2001_02) == 42, "board_commands.ini sends engine type UNUSED42 for 2001-02");
static_assert(static_cast<int>(MIATA_NB2_2001_02) < 128, "TunerStudio's engineType field is 7 bits");

// The six model-year presets: engine types MAZDA_MIATA_NA6 / NA94 / NA96 / NB1 / NB2 (2003-05) and MIATA_NB2_2001_02.
void miataApplyYearPreset(engine_type_e engineType);
// Runs after every engine preset.
void miataAfterTuneDefaults(engine_type_e engineType);
// Board slow callback: expires old warnings on schedule. rusEFI otherwise only does that while TunerStudio (or Lua /
// SD logging) polls, so with no laptop connected a one-off start-up warning (e.g. NB "not firing until cam sync") would
// keep the check engine light blinking.
void miataPeriodicSlowCallback();
// rusEFI's NB base tables (VE, ignition, injector lag, cranking, idle; the VVT target table if vvt). miata_nb_tune.cpp
void miataSetNbBaseTune(bool vvt);

// ---- output control pins held low while nothing uses them (parked by board_configuration.cpp) ----
// The fifteen low-side driver inputs, then the four ignition driver inputs.
constexpr size_t MIATA_PARKED_PIN_COUNT = 19;
extern const Gpio miataParkedPins[MIATA_PARKED_PIN_COUNT];
// Whether a control pin has to be (re)parked as an input with pull-down. owner: getPinFunction(), nullptr when no rusEFI
// function has the pin; moder, pupdr: the pin's two bits in the port's MODER and PUPDR registers.
bool miataPinNeedsParking(const char* owner, uint32_t moder, uint32_t pupdr);
