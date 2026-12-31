/**
 * @file miata_board.cpp
 * @brief Board defaults, pinned board facts and the six model-year presets of the miata-ecus board.
 *
 * All four motherboards route the same daughterboard signals (OUT_INJ1, IN_HALL1, ...) to the right pins of their
 * year's harness connector, so one firmware serves every year. The year is picked in TunerStudio
 * (Popular Vehicles, see board_popular_vehicles.ini); that only changes engine facts and the few outputs whose job
 * differs between years (see miataApplyYearPreset()).
 */

#include "pch.h"

#ifndef EFI_BOOTLOADER

#include "miata_board.h"
#include "miata_pins.h"
#include "mazda_miata_1_6.h"
#include "mazda_miata_na8.h"

float miataGetThermistorSupplyVoltage(adc_channel_e channel) {
	if (channel == MIATA_IN_CLT || channel == MIATA_IN_IAT) {
		return MIATA_TEMP_SUPPLY;
	}
	return 5.0f;
}

/**
 * Facts of the PCB. Re-applied after every tune load and TunerStudio write, so they can't drift.
 */
void miataBoardConfigOverrides() {
	engineConfiguration->adcVcc = 3.3f;
	engineConfiguration->analogInputDividerCoefficient = MIATA_ANALOG_DIVIDER;
	engineConfiguration->vbattAdcChannel = MIATA_IN_VBATT;
	engineConfiguration->vbattDividerCoeff = MIATA_VBATT_DIVIDER;

	engineConfiguration->clt.adcChannel = MIATA_IN_CLT;
	engineConfiguration->iat.adcChannel = MIATA_IN_IAT;
	engineConfiguration->clt.config.bias_resistor = MIATA_TEMP_BIAS;
	engineConfiguration->iat.config.bias_resistor = MIATA_TEMP_BIAS;

	// The only CAN bus: the STM32's CAN2 peripheral on PB12/PB13 (U10, TJA1042T/3), set up as rusEFI's FIRST bus.
	// rusEFI picks the CAN peripheral from the pins, so PB12/PB13 on bus 1 runs on CAN2. Everything rusEFI sends on
	// its first bus by default (the extended CAN broadcast it enables in every fresh tune, dashboard broadcasts, the
	// wideband) then goes out on the one bus that is wired. With the pins on rusEFI's second bus instead, the first
	// broadcast hit an unconfigured bus 1 and raised a critical error ("Send: CAN1 device not configured"), which
	// stops fuel and spark: found by the firmware-in-the-loop run (firmware/sim).
	engineConfiguration->canTxPin = Gpio::B13;
	engineConfiguration->canRxPin = Gpio::B12;
	engineConfiguration->can2TxPin = Gpio::Unassigned;
	engineConfiguration->can2RxPin = Gpio::Unassigned;
	engineConfiguration->widebandOnSecondBus = false;

	// microSD socket (rev 0.10) on SPI2. On a rev 0.9 board these four pins are not connected: rusEFI finds no card
	// and carries on.
	engineConfiguration->is_enabled_spi_2 = true;
	engineConfiguration->spi2sckPin = MIATA_SD_SCK;
	engineConfiguration->spi2misoPin = MIATA_SD_MISO;
	engineConfiguration->spi2mosiPin = MIATA_SD_MOSI;
	engineConfiguration->sdCardSpiDevice = SPI_DEVICE_2;
	engineConfiguration->sdCardCsPin = MIATA_SD_CS;
}

/**
 * MPX5700AP on the motherboard: Vout = 5 V x (0.0012858 x P[kPa] + 0.04), so 0.2 V at 0 kPa and 4.70 V at 700 kPa.
 */
static void setMpx5700() {
	engineConfiguration->map.sensor.type = MT_CUSTOM;
	engineConfiguration->map.sensor.hwChannel = MIATA_IN_MAP;
	engineConfiguration->mapLowValueVoltage = 0.2f;
	engineConfiguration->map.sensor.lowValue = 0;
	engineConfiguration->mapHighValueVoltage = 4.70f;
	engineConfiguration->map.sensor.highValue = 700;
}

/**
 * Air temperature: the car's own Mazda sensor, on its own wires (inside the airflow meter on 1990-97, so the meter stays
 * plugged in; a separate sensor in the air filter box on 1999-2005). Mazda's tables: 13.6-18.4 kohm at -20 C,
 * 2.21-2.69 kohm at 20 C, 493-667 ohm at 60 C (1990 workshop manual, airflow meter THA-E2) and 2.21-2.69 kohm at 20 C,
 * 0.29-0.354 kohm at 80 C (2005 manual, IAT sensor). The points below are the middles of those ranges; the fit passes
 * through 584 ohm at 60 C, inside the 1990 range. rusEFI's own 1.6 curve (16150 / 1150 / 330 ohm at -20 / 40 / 80 C)
 * is the same sensor. Set after every preset, not in the config overrides, so a user's own curve survives a reboot
 * (a GM open-element sensor, for a car whose airflow meter comes out: -20 C 28146, 40 C 1443, 100 C 175.3 ohm, entered
 * in TunerStudio). The bias resistor and supply stay the board's (miataBoardConfigOverrides).
 */
static void setMazdaIat() {
	setAtSensor(&engineConfiguration->iat, -20, 16000, 20, 2450, 80, 322);
}

static void setOutputs() {
	// Wasted spark uses ignitionPins[0] (cylinders 1&4) and [2] (2&3); [1] and [3] are for a coil-on-plug conversion.
	engineConfiguration->ignitionPins[0] = MIATA_IGN1;
	engineConfiguration->ignitionPins[1] = MIATA_IGN3;
	engineConfiguration->ignitionPins[2] = MIATA_IGN2;
	engineConfiguration->ignitionPins[3] = MIATA_IGN4;

	// In batch mode rusEFI fires each injector with its 360-degree twin, so on the 1989-95 harness (INJ1 and INJ2
	// wired, two injectors each) both groups fire once per revolution. INJ3/INJ4 are for a sequential conversion.
	engineConfiguration->injectionPins[0] = MIATA_INJ1;
	engineConfiguration->injectionPins[1] = MIATA_INJ2;
	engineConfiguration->injectionPins[2] = MIATA_INJ3;
	engineConfiguration->injectionPins[3] = MIATA_INJ4;

	engineConfiguration->idle.solenoidPin = MIATA_IACV;
	engineConfiguration->fuelPumpPin = MIATA_FP;
	engineConfiguration->acRelayPin = MIATA_AC;
	engineConfiguration->fanPin = MIATA_FAN;
	engineConfiguration->fan2Pin = MIATA_LS7;
	engineConfiguration->malfunctionIndicatorPin = MIATA_CEL;
	engineConfiguration->tachOutputPin = MIATA_TACH;
	engineConfiguration->boostControlPin = MIATA_BOOST;

	// Year-specific, set by applyYearPreset().
	engineConfiguration->mainRelayPin = Gpio::Unassigned;
	engineConfiguration->alternatorControlPin = Gpio::Unassigned;
	engineConfiguration->vvtPins[0] = Gpio::Unassigned;
	engineConfiguration->o2heaterPin = Gpio::Unassigned;
}

static void setInputs() {
	// NA (TT_MAZDA_MIATA_NA): the primary channel is the 2-pulse cam signal SGC, the secondary the 4-pulse SGT.
	engineConfiguration->triggerInputPins[0] = MIATA_HALL2;
	engineConfiguration->triggerInputPins[1] = MIATA_HALL1;
	engineConfiguration->camInputs[0] = Gpio::Unassigned;

	engineConfiguration->vehicleSpeedSensorInputPin = MIATA_SW1;
	engineConfiguration->acSwitch = MIATA_SW2;
	engineConfiguration->clutchDownPin = MIATA_SW3;

	engineConfiguration->tps1_1AdcChannel = MIATA_IN_TPS;
	engineConfiguration->tps1_2AdcChannel = EFI_ADC_NONE;
	engineConfiguration->mafAdcChannel = MIATA_IN_AUX3;
	// No analog AFR input by default: the on-board wideband reports over CAN (enableAemXSeries below), and rusEFI
	// refuses to run with both ("Please pick either analog AFR or CAN AFR input not both" is a critical error,
	// found by the firmware-in-the-loop run). For an external 0-5 V wideband on the AUX header, set the AFR input
	// to MIATA_IN_AFR (PC4) in TunerStudio and turn the CAN wideband off.
	engineConfiguration->afr.hwChannel = EFI_ADC_NONE;

	// Ignition-switch sense: only years whose harness has the wire set it (see setIgnitionSense()). With a channel
	// assigned rusEFI trusts it, and a missing wire would read "key off" and cut fuel and spark. Without one it uses
	// the battery voltage, which comes from the key-switched main relay on 1989-2002.
	engineConfiguration->ignKeyAdcChannel = EFI_ADC_NONE;
	engineConfiguration->ignKeyAdcDivider = MIATA_VBATT_DIVIDER;
}

// 2003-05 only: 4S (IG1). The ECU needs it there to know when to drop the main relay it holds.
// Not 1989-95: their 1C is the starter (START) signal, live only while cranking (Link's MX5 pinout: "Start Signal").
// As ignition sense it would read "key off" as soon as the key springs back from START, and rusEFI would cut fuel and
// spark. The key-switched main relay on 1B already tells the ECU the key is on.
static void setIgnitionSense() {
	engineConfiguration->ignKeyAdcChannel = MIATA_IN_VIGN;
}

// 1989-95: harness cavity 2I is the igniter's signal INTO the ECU; the igniter drives the tachometer itself (the 1990-93
// coil-on-plug conversion notes and rusEFI's 1994 pinout both show 2I as an input). An ECU tach output on that wire
// would fight the igniter, so the output is left unassigned. After a coil-on-plug conversion with the igniter removed,
// fit JP5 on the 1989-95 motherboard and set the tach output to "Tach (J1-11)" in TunerStudio.
static void miataNoTachOutput() {
	engineConfiguration->tachOutputPin = Gpio::Unassigned;
}

// A/C request and clutch switch: the stock ECU's terminal tables give B+ with the switch open and under 2.5 V with it
// closed (1989-95 1Q / 1V, 1996-97 1K A/C and 1L clutch, 1999-2000 1P A/C, 2001-05 4F / 4I; the 1999-2000 wiring diagram
// shows 3I switched to ground), so the switch pulls the wire to ground and the ECU supplies the pull-up. On the motherboard that pull-up is R21 (A/C) and R22 (clutch), 4.7k to
// VBAT_IN, fitted from motherboard rev 0.15 (1989-95) / 0.11 (1996-2005); the input then reads high with the switch open, so both inputs are active low.
// rusEFI inverts the A/C input only for PI_PULLUP (hw_layer/debounce.cpp), and the clutch input for the PI_INVERTED_*
// modes (hw_layer/io_pins.cpp); the processor's own pull-up is weak against the board's 10k divider and does nothing.
// A motherboard without R21 / R22 (the boards ordered in November 2026) reads both inputs low all the time, which
// with this polarity means "A/C requested" and "clutch pressed": fit the two resistors, or set the A/C switch and
// clutch pins to none in TunerStudio (ordered-boards/2026-11/BRING-UP.md).
static void setSwitchInputPolarity() {
	engineConfiguration->acSwitchMode = PI_PULLUP;
	engineConfiguration->clutchDownPinMode = PI_INVERTED_DEFAULT;
}

// 1989-95: rusEFI's NA presets set the idle PID's lower limit to 20 % ("below 20% this valve seems to be opening for
// fail-safe idle air", from when the PID output was the valve position itself) and leave the upper limit at
// rusEFI's default, also 20 %. The closed-loop part is added to the open-loop position, so it was a fixed +20 % that
// never followed rpm. Use rusEFI's own 1996-97 preset instead (same idle air valve, same controller): -20 to +20 %
// around the open-loop position, with its gains and integrator limits.
static void setNaIdlePid() {
	engineConfiguration->idleRpmPid.pFactor = 0.0065;
	engineConfiguration->idleRpmPid.iFactor = 0.3;
	engineConfiguration->idleRpmPid.dFactor = 0.002;
	engineConfiguration->idleRpmPid.minValue = -20;
	engineConfiguration->idleRpmPid.maxValue = 20;
	engineConfiguration->idlerpmpid_iTermMin = -15;
	engineConfiguration->idlerpmpid_iTermMax = 30;
}

// 1989-97: rusEFI's NA fuel table asks for about 125 % filling at full load near the red line, a third more fuel than these
// engines are estimated to need. That takes the stock injectors past rusEFI's duty limits (96 % for 0.5 s, 110 % at once), and
// that fuel cut lasts until the driver lifts. Take fuel out of that corner only: nothing below 60 kPa or 4700 rpm, the
// full amount from 82 kPa and 5800 rpm. It stays on the rich side of the estimate: 0.82 on the 1.6, 0.90 on the 1.8, whose
// injectors have more room. To be confirmed with a wideband log at full throttle.
static void trimNaFuelTable(float atFullLoad) {
	for (int l = 0; l < VE_LOAD_COUNT; l++) {
		for (int r = 0; r < VE_RPM_COUNT; r++) {
			float byLoad = clampF(0, (config->veLoadBins[l] - 60.0f) / (82.0f - 60.0f), 1);
			float byRpm = clampF(0, (config->veRpmBins[r] - 4700.0f) / (5800.0f - 4700.0f), 1);
			config->veTable[l][r] = config->veTable[l][r] * (1 - (1 - atFullLoad) * byLoad * byRpm);
		}
	}
}

// Protections for a fresh tune, after the year preset (the rev limit they scale from is the preset's):
// - MAP fallback: rusEFI uses mapEstimateTable (TPS x rpm) when the MAP sensor reads out of range. Its default is a
//   flat 60 kPa, about 40 % lean at full throttle. This one follows a normally aspirated engine: about 30 kPa closed,
//   rising towards the 100 kPa of an open throttle faster at low rpm, and never above 100 kPa (a boosted car's own
//   table belongs in its tune). With no throttle sensor (1989-93 manual cars) it reads the closed-throttle row.
// - Overboost cut at 170 kPa absolute (about 10 psi): no normally aspirated car gets there, and it catches a stuck
//   wastegate on a turbo kit; raise it with the boost tune.
// - Lambda protection: cut when the wideband reads more than 0.15 lean of the target for 0.5 s above 2500 rpm, 60 %
//   load and 50 % throttle (rusEFI's thresholds; its deviation table is otherwise all zeros). A sensor that isn't
//   reading (warming up, unplugged) never cuts. A rev 0.9 daughterboard reads about lambda 1.0 until its R110 is
//   replaced, which would cut at full throttle: replace R110 or turn this off.
// - Cold engine rev limit: 4000 rpm at -20 C, 4500 at 0 C, 5500 at 40 C and the preset's limit from 70 C.
static void setProtections() {
	for (int t = 0; t < MAP_EST_LOAD_COUNT; t++) {
		for (int r = 0; r < MAP_EST_RPM_COUNT; r++) {
			float tps = config->mapEstimateTpsBins[t];
			float krpm = std::max(0.5f, config->mapEstimateRpmBins[r] / 1000.0f);
			config->mapEstimateTable[t][r] = 100.0f - 70.0f * expf(-0.125f * tps / krpm);
		}
	}

	engineConfiguration->boostCutPressure = 170;

	engineConfiguration->lambdaProtectionEnable = true;
	setTable(config->lambdaMaxDeviationTable, 0.15f);

	engineConfiguration->useCltBasedRpmLimit = true;
	copyArray(config->cltRevLimitRpmBins, { -20, 0, 40, 70 });
	int hard = engineConfiguration->rpmHardLimit;
	copyArray(config->cltRevLimitRpm, { std::min(4000, hard), std::min(4500, hard), std::min(5500, hard), hard });
}

/**
 * Defaults for a fresh tune, before the year preset.
 */
void miataBoardDefaultConfiguration() {
	setOutputs();
	setInputs();

	// On-board FOME/rusEFI wideband, CAN index 0.
	engineConfiguration->canReadEnabled = true;
	engineConfiguration->canWriteEnabled = true;
	engineConfiguration->enableAemXSeries = true;

	// Closed-loop fuel from the on-board wideband, on by default: every board has the sensor input, and the base
	// tables were tuned on other cars, so let the ECU trim towards the target lambda once the engine is warm
	// (rusEFI's defaults: after 60 s, coolant above 60 C, AFR 12-17). Idle and cruise may move 10 % either way.
	// Under load it may add 10 % but remove only 5 %: a sensor that wrongly reads rich must not lean a loaded
	// engine out. With no sensor fitted there is no reading and no correction. A fresh tune only: turn "Short term
	// fuel trim" off in TunerStudio and it stays off.
	engineConfiguration->fuelClosedLoopCorrectionEnabled = true;
	for (int region : { ftRegionIdle, ftRegionCruise, ftRegionPower }) {
		engineConfiguration->stft.cellCfgs[region].maxAdd = 10;
		engineConfiguration->stft.cellCfgs[region].maxRemove = region == ftRegionPower ? 5 : 10;
	}

	engineConfiguration->cylindersCount = 4;
	engineConfiguration->firingOrder = FO_1_3_4_2;

	// Log to the microSD card when one is fitted (rev 0.10). A fresh tune only.
	engineConfiguration->isSdCardEnabled = true;
	// Flex fuel and nitrous ship off, with no pins assigned: an assigned flex input with no sensor on it reads as a
	// failed sensor. To use them, pick "Flex input (J2-24)" as the flex sensor pin, or "Nitrous arm (J2-25)" as the
	// nitrous trigger and a spare output (boost, second fan) as the nitrous relay, in TunerStudio.
	engineConfiguration->flexSensorPin = Gpio::Unassigned;
	engineConfiguration->nitrousControlEnabled = false;
}

// --- NB (1999-2005). rusEFI's own NB presets are built for Hellen boards only, so the engine facts are repeated
// here (values from rusEFI's config/engines/mazda/mazda_miata_vvt.cpp), and its NB base tables (VE, ignition,
// injector lag, cranking, idle, VVT target) are loaded by miataSetNbBaseTune() in miata_nb_tune.cpp.
static void setMiataNbCommon() {
	engineConfiguration->displacement = 1.839;
	engineConfiguration->cylindersCount = 4;
	engineConfiguration->firingOrder = FO_1_3_4_2;
	engineConfiguration->cylinderBore = 83;
	engineConfiguration->rpmHardLimit = 7200;
	strcpy(engineConfiguration->engineMake, ENGINE_MAKE_MAZDA);

	engineConfiguration->injectionMode = IM_SEQUENTIAL;
	engineConfiguration->ignitionMode = IM_WASTED_SPARK;

	// Crank on HALL1, cam on HALL2.
	engineConfiguration->trigger.type = trigger_type_e::TT_MIATA_VVT;
	engineConfiguration->triggerInputPins[0] = MIATA_HALL1;
	engineConfiguration->triggerInputPins[1] = Gpio::Unassigned;
	engineConfiguration->camInputs[0] = MIATA_HALL2;
	engineConfiguration->vvtMode[0] = VVT_MIATA_NB;
	engineConfiguration->vvtOffsets[0] = 98;

	engineConfiguration->cranking.rpm = 400;
	engineConfiguration->ignitionDwellForCrankingMs = 4;

	engineConfiguration->idleMode = idle_mode_e::IM_AUTO;
	engineConfiguration->useIdleTimingPidControl = true;
	engineConfiguration->idlePidRpmUpperLimit = 350;
	engineConfiguration->idlePidRpmDeadZone = 100;
	engineConfiguration->iacByTpsTaper = 6;
	engineConfiguration->acIdleExtraOffset = 15;
	engineConfiguration->idleRpmPid.pFactor = 0.0065;
	engineConfiguration->idleRpmPid.iFactor = 0.3;
	engineConfiguration->idleRpmPid.dFactor = 0.002;
	engineConfiguration->idleRpmPid.minValue = -8;
	engineConfiguration->idleRpmPid.maxValue = 10;
	engineConfiguration->idlerpmpid_iTermMin = -15;
	engineConfiguration->idlerpmpid_iTermMax = 30;

	// Both fans run with the A/C, as on the stock car: Mazda's 2000 terminal table has the condenser fan's wire 1I low with
	// the A/C on, its 2001 test expects both fans, and its 2005 diagram gives the condenser fan (2C) the A/C clutch.
	engineConfiguration->fan1AcMode = fan_ac_mode_e::Relay;
	engineConfiguration->fan2AcMode = fan_ac_mode_e::Relay;
	engineConfiguration->tachPulsePerRev = 2;

	// The NB charging voltage is set by the engine computer: harness pin 1O (NB1) / 3M (NB2) is a logic-level PWM
	// input to the regulator inside the alternator, not the field coil itself (a scope on a stock 1999 ECU showed
	// 250 Hz; working MS3 / ECUMaster set-ups drive it from a low side with a 1k pull-up to 5 V, about 5 mA).
	// Alternator control ships OFF until a car has been checked (VERIFICATION.md M5): with the ECU unplugged and the
	// key on, the wire either already sits high (the alternator pulls it up: just turn on "Alternator control") or
	// near 0 V (then fit 1k + 1N4148 from the AUX header's 5 V pin to its ALT pin first). The pin and PID are set up.
	engineConfiguration->alternatorControlPin = MIATA_ALT;
	engineConfiguration->alternatorPwmFrequency = 250;   // as the stock ECU
	engineConfiguration->isAlternatorControlEnabled = false;
	// A rev 0.10 board measures VBATT at the battery input itself, so a 14.0 V target holds the ECU's battery pin at
	// 14.0 V. A rev 0.9 board measures after the reverse diode D7 and the PTC F1 and reads 0.3-0.4 V low: there the
	// same target holds the battery near 14.3-14.4 V. Both are inside the stock NB regulator's range, so one table
	// serves both boards; raise it to 14.3 V on a rev 0.10 board to match, or follow a voltmeter at the battery.
	setTable(config->alternatorVoltageTargetTable, 14.0f);
	engineConfiguration->alternatorControl.offset = 20;
	engineConfiguration->alternatorControl.pFactor = 16;
	engineConfiguration->alternatorControl.iFactor = 8;
	engineConfiguration->alternatorControl.dFactor = 0.1;
	engineConfiguration->alternatorControl.periodMs = 10;

	setCommonNTCSensorParameters(&engineConfiguration->clt);
	setCommonNTCSensorParameters(&engineConfiguration->iat);

	// Knock sensor on IN_KNOCK (PA3, ADC3).
	engineConfiguration->enableSoftwareKnock = true;

	// Speedo gear matched to the diff: 1.12 sensor turns per wheel turn, 4 pulses per turn.
	engineConfiguration->vssGearRatio = 3.909 * 6 / 21;
	engineConfiguration->vssToothCount = 4;
}

static void setMiataNb1() {
	setMiataNbCommon();
	strcpy(engineConfiguration->engineCode, "NB1");
	engineConfiguration->injector.flow = 256;
	miataSetNbBaseTune(false);
	// No VVT on the NB1: the VVT driver runs the front O2 sensor heater (harness pin 1U).
	engineConfiguration->o2heaterPin = MIATA_VVT;
	// MAINRLY drives the VICS solenoid (3Q); rusEFI has no VICS strategy, so set it up as a GPPWM output if wanted.
}

// early: the 2001-02 variant (engine type MIATA_NB2_2001_02), otherwise 2003-05 (MAZDA_MIATA_NB2).
static void setMiataNb2(bool early) {
	setMiataNbCommon();
	strcpy(engineConfiguration->engineCode, "NB2");
	engineConfiguration->injector.flow = 265;
	engineConfiguration->fuelReferencePressure = 400; // returnless system, 58 psi
	engineConfiguration->injectorCompensationMode = ICM_FixedRailPressure;
	miataSetNbBaseTune(true);

	if (!early) {
		// 2003-05: the ECU holds the main relay (3H) and senses the key on 4S.
		engineConfiguration->mainRelayPin = MIATA_MAINRLY;
		setIgnitionSense();
	}
	// 2001-02: the key switches the main relay and 4S/3H are not wired, so neither is used.

	// VVT oil control valve (pin 4R). The target table is rusEFI's NB2 table (miataSetNbBaseTune).
	engineConfiguration->vvtPins[0] = MIATA_VVT;
	engineConfiguration->auxPid[0].pFactor = 2;
	engineConfiguration->auxPid[0].iFactor = 0.005;
	engineConfiguration->auxPid[0].dFactor = 0.002;
	engineConfiguration->auxPid[0].offset = 33;
	engineConfiguration->auxPid[0].minValue = 20;
	engineConfiguration->auxPid[0].maxValue = 90;
}

/**
 * Year presets for the engine types this board's Popular Vehicles dialog offers. rusEFI handles those types only on
 * Hellen boards, so they reach us here as "unknown".
 */
void miataApplyYearPreset(engine_type_e engineType) {
	switch (engineType) {
	case engine_type_e::MAZDA_MIATA_NA6:
		// 1989-93: batch fire, VAF, wasted spark. The stock harness has two injectors on each of 2U and 2V. rusEFI's
		// batch mode fires each cylinder's output together with the cylinder 360 degrees away (1 with 4, 3 with 2 in
		// the 1-3-4-2 order), so each output opens once per revolution.
		// 1989-95 motherboard, links R38 / R39 not fitted (its 1989-93 version; up to rev 0.18 JP1 / JP2 without shunts): INJ1 works
		// 2U and INJ2 works 2V, one driver for the two injectors on each wire, as on rusEFI's Hellen NA6 and
		// Speeduino's NA6 boards; INJ3 / INJ4 switch with nothing connected. With R38 / R39 fitted (JP1 / JP2 on SEQ) they reach
		// 2Y / 2Z (1993 California cars and cars rewired to one wire per injector; 2Z is the A/T unit on the other automatics).
		// JP1 / JP2 on PAIR (rev 0.12 to 0.18), and the 1989-93 motherboards rev 0.6 to 0.11 with their fixed links: INJ4 is in parallel
		// with INJ1 on 2U and INJ3 with INJ2 on 2V. Batch mode switches the two drivers of a wire together, so this
		// preset is right for those boards too; sequential mode would not be (twice the fuel).
		// The "cylinder" numbers below are rusEFI's output slots, not the injectors on each wire: in the car 2U feeds
		// injectors 1 and 3 and 2V feeds 2 and 4. In batch mode that doesn't matter.
		setMazdaMiataNA6();
		trimNaFuelTable(0.82f);
		setNaIdlePid();
		miataNoTachOutput();
		engineConfiguration->injectionMode = IM_BATCH;
		engineConfiguration->injectionPins[0] = MIATA_INJ1;   // slot 1 -> 2U
		engineConfiguration->injectionPins[1] = MIATA_INJ2;   // slot 2 -> 2V
		engineConfiguration->injectionPins[2] = MIATA_INJ3;   // slot 3 -> 2Y with R38 (R238) fitted: injector 3 on 1993 California cars
		engineConfiguration->injectionPins[3] = MIATA_INJ4;   // slot 4 -> 2Z with R39 (R239) fitted: injector 4 on 1993 California cars
		// Fuel pump: on these cars a contact in the vane airflow meter switches the circuit opening relay, and the
		// harness has no wire in the ECU's pump cavity 2T. The meter stays plugged in (its air-temperature sensor is
		// the one the ECU reads), so the stock pump circuit works as it always has and the FP output (2T) switches
		// nothing unless a 2T wire is added. A car whose meter comes out runs the pump relay on the meter's old signal
		// wire 2O instead: JP6 on BOOST, a link in the meter plug from its pump-contact cavity to its signal cavity
		// (as on Speeduino's NA6 board), and in TunerStudio the Fuel pump pin on the boost output and boost control
		// off (INSTALL.md, "Taking the airflow meter out").
		break;
	case engine_type_e::MAZDA_MIATA_NA94:
		// 1994-95: four injector wires (2U/2V/2Y/2Z), sequential like rusEFI's own 1994 preset.
		setMazdaMiataNA94();
		trimNaFuelTable(0.90f);
		setNaIdlePid();
		miataNoTachOutput();
		break;
	case engine_type_e::MAZDA_MIATA_NA96:
		// 1996-97: sequential; the VVT driver runs the front O2 heater (harness pin 3M).
		setMazdaMiata96();
		trimNaFuelTable(0.90f);
		engineConfiguration->o2heaterPin = MIATA_VVT;
		break;
	case engine_type_e::MAZDA_MIATA_NB1:
		setMiataNb1();
		break;
	case engine_type_e::MAZDA_MIATA_NB2:
		// 2003-05
		setMiataNb2(false);
		break;
	case MIATA_NB2_2001_02:
		// 2001-02: its own engine type, so the stored tune says which NB2 it is (see miata_board.h)
		setMiataNb2(true);
		break;
	default:
		firmwareError(ObdCode::CUSTOM_UNEXPECTED_ENGINE_TYPE, "Engine type %d is not set up for the miata-ecu board", (int)engineType);
		break;
	}
}

/**
 * Runs after every engine preset: put back the facts a preset may have overwritten.
 */
void miataAfterTuneDefaults(engine_type_e) {
	miataBoardConfigOverrides();
	setMpx5700();
	setMazdaIat();
	setSwitchInputPolarity();
	setProtections();
}

void miataPeriodicSlowCallback() {
	engine->engineState.warnings.refreshTs();
}

// The low-side control lines have no pull-downs on the MCU side of the level shifters, and the ignition lines only RN1's
// 10k. rusEFI's default board.h starts every pin as input with pull-down, but a pin rusEFI releases goes to
// input-with-pull-UP: that would switch a low side on, and it holds an ignition line at 0.66 V (0.86 V at worst), where
// the TC4427A and the 74HCT04 only guarantee "low" up to 0.8 V, so the coil could stay charged. Low is off for all of them.
const Gpio miataParkedPins[MIATA_PARKED_PIN_COUNT] = {
	MIATA_INJ1, MIATA_INJ2, MIATA_INJ3, MIATA_INJ4, MIATA_IACV, MIATA_VVT, MIATA_BOOST, MIATA_ALT,
	// rev 0.8: the relay / lamp / tach outputs moved from a ULN2003 to ZXMS6004 drivers behind U12
	MIATA_FP, MIATA_MAINRLY, MIATA_AC, MIATA_FAN, MIATA_CEL, MIATA_TACH, MIATA_LS7,
	MIATA_IGN1, MIATA_IGN2, MIATA_IGN3, MIATA_IGN4,
};

bool miataPinNeedsParking(const char* owner, uint32_t moder, uint32_t pupdr) {
	if (owner != nullptr) {
		return false;                    // a rusEFI function has the pin, whatever state it is in
	}
	return moder != 0U || pupdr != 2U;   // anything but input with pull-down
}

#endif // EFI_BOOTLOADER
