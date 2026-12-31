/**
 * @file test_miata_ecu.cpp
 * @brief Engine simulation of the miata-ecus board for every model year, inside rusEFI's own unit-test engine.
 *
 * The tests build the tune exactly as the real board does (rusEFI defaults -> miataBoardDefaultConfiguration ->
 * miataBoardConfigOverrides -> year preset through the "unknown engine type" hook -> miataAfterTuneDefaults), feed
 * crank/cam signals, and record every edge on every output pin, keyed by the STM32 pin it is wired to.
 *
 * Signals:
 *  - real logic-analyser captures that ship with rusEFI (NA CAS cranking, NB2 crank+cam cranking);
 *  - steady running at several speeds: NA from rusEFI's TT_MAZDA_MIATA_NA wheel, NB from one 720-degree cycle of
 *    crank and cam edges extracted from the NB2 capture (11 cycles averaged, see NB_CYCLE).
 *
 * Each run prints "MIATA|..." lines that firmware/tools/sim_report.py turns into the end-to-end harness check.
 */

#include "pch.h"

#include "miata_board.h"
#include "miata_pins.h"
#include "board_overrides.h"
#include "logicdata_csv_reader.h"
#include "trigger_emulator_algo.h"
#include "trigger_central.h"
#include "engine_math.h"
#include "malfunction_central.h"
#include "fuel_math.h"

#include <cmath>
#include <tuple>
#include <map>
#include <set>
#include <string>
#include <vector>

using ::testing::_;
using ::testing::Return;

namespace {

engine_type_e g_year;
bool g_knockRequested;

// rusEFI's unit-test build has no software knock (the board build enables it in board.mk), and rusEFI refuses a tune
// asking for it there. Record what the preset asked for, then switch it off for the simulation only.
void afterTuneHook(engine_type_e t) {
	miataAfterTuneDefaults(t);
	g_knockRequested = engineConfiguration->enableSoftwareKnock;
	engineConfiguration->enableSoftwareKnock = false;
}

// Gpio::A0 = 2, then 16 pins per port
std::string pinName(Gpio pin) {
	int v = static_cast<int>(pin);
	if (v < 2) {
		return "-";
	}
	return std::string("P") + char('A' + (v - 2) / 16) + std::to_string((v - 2) % 16);
}

void applyYearHook(engine_type_e) {
	miataApplyYearPreset(g_year);
}

// On the real board resetConfigurationExt() calls DefaultConfiguration then ConfigOverrides (EFI_PROD_CODE only);
// the unit-test build runs this callback at that same point instead.
void boardCallback(engine_configuration_s*) {
	miataBoardDefaultConfiguration();
	miataBoardConfigOverrides();
}

engine_type_e installMiataHooks(engine_type_e year) {
	g_year = year;
	custom_board_applyUnknownType = applyYearHook;
	custom_board_AfterTuneDefaults = afterTuneHook;
	custom_board_getThermistorSupplyVoltage = miataGetThermistorSupplyVoltage;
	custom_board_ConfigOverrides = miataBoardConfigOverrides;
	custom_board_periodicSlowCallback = miataPeriodicSlowCallback;
	// Out of range, so applyEngineType() takes its default: branch into custom_board_applyUnknownType - exactly the
	// path MAZDA_MIATA_* take on this board in production (rusEFI handles them only on Hellen boards; the unit-test
	// build defines HW_HELLEN, so passing them directly would run the Hellen presets instead of ours).
	return static_cast<engine_type_e>(200);
}

struct HookReset {
	~HookReset() {
		custom_board_applyUnknownType.reset();
		custom_board_AfterTuneDefaults.reset();
		custom_board_getThermistorSupplyVoltage.reset();
		custom_board_ConfigOverrides.reset();
		custom_board_periodicSlowCallback.reset();
	}
};

const char* yearName(engine_type_e t) {
	switch (t) {
	case engine_type_e::MAZDA_MIATA_NA6: return "1989-93";
	case engine_type_e::MAZDA_MIATA_NA94: return "1994-95";
	case engine_type_e::MAZDA_MIATA_NA96: return "1996-97";
	case engine_type_e::MAZDA_MIATA_NB1: return "1999-2000";
	case MIATA_NB2_2001_02: return "2001-02";
	case engine_type_e::MAZDA_MIATA_NB2: return "2003-05";
	default: return "?";
	}
}

// 2001-02 or 2003-05
bool isNb2(engine_type_e t) {
	return t == engine_type_e::MAZDA_MIATA_NB2 || t == MIATA_NB2_2001_02;
}

bool isNb(engine_type_e t) {
	return t == engine_type_e::MAZDA_MIATA_NB1 || isNb2(t);
}

class MiataEcu {
public:
	HookReset hookReset; // declared first: destroyed after eth
	EngineTestHelper eth;

	explicit MiataEcu(engine_type_e year) : eth(installMiataHooks(year), boardCallback) {
		engineConfiguration->engineType = year;
		// Load: unit tests replace the airmass model with a mock. 0.2 g/cyl ~ light cruise on a 1.8.
		EXPECT_CALL(*eth.mockAirmass, getAirmass(_, _)).WillRepeatedly(Return(AirmassResult{0.2f, 50.0f}));
		Sensor::setMockValue(SensorType::BatteryVoltage, 13.8);
		Sensor::setMockValue(SensorType::Clt, 85);
		Sensor::setMockValue(SensorType::Iat, 25);
		Sensor::setMockValue(SensorType::Tps1, 10);
		Sensor::setMockValue(SensorType::Map, 50);
	}
};

// ---- output recorder ---------------------------------------------------------------------------------------------

struct Edge {
	double tUs;
	bool on;
	float angle; // engine angle after TDC #1, NaN if not known yet
};

struct Probe {
	std::string name;
	OutputPin* pin;
	int last = 0;
	std::vector<Edge> edges;
};

float engineAngleNow() {
	auto phase = engine->triggerCentral.getCurrentEnginePhase(getTimeNowNt());
	if (!phase) {
		return NAN;
	}
	float a = phase.Value - tdcPosition();
	a = std::fmod(a, 720.0f);
	if (a < 0) {
		a += 720;
	}
	return a;
}

class Recorder {
public:
	std::vector<Probe> probes;

	Recorder() {
		for (int i = 0; i < 4; i++) {
			add("coil" + std::to_string(i + 1), &enginePins.coils[i]);
			add("inj" + std::to_string(i + 1), &enginePins.injectors[i]);
		}
		add("fuelPump", &enginePins.fuelPumpRelay);
		add("tach", &enginePins.tachOut);
		add("cel", &enginePins.checkEnginePin);
		add("fan", &enginePins.fanRelay);
		add("fan2", &enginePins.fanRelay2);
		add("acRelay", &enginePins.acRelay);
		add("mainRelay", &enginePins.mainRelay);
		add("o2heater", &enginePins.o2heater);
		add("alternator", &enginePins.alternatorPin);
		add("idleValve", &enginePins.idleSolenoidPin);
	}

	void add(const std::string& name, OutputPin* pin) {
		probes.push_back(Probe{name, pin, pin->getLogicValue(), {}});
	}

	void sample() {
		double t = getTimeNowUs();
		float angle = NAN;
		bool angleDone = false;
		for (auto& p : probes) {
			int v = p.pin->getLogicValue();
			if (v != p.last) {
				if (!angleDone) {
					angle = engineAngleNow();
					angleDone = true;
				}
				p.edges.push_back(Edge{t, v != 0, angle});
				p.last = v;
			}
		}
	}

	void clear() {
		for (auto& p : probes) {
			p.edges.clear();
		}
	}

	Probe& get(const std::string& name) {
		for (auto& p : probes) {
			if (p.name == name) {
				return p;
			}
		}
		throw std::runtime_error(name);
	}
};

// Moves simulated time forward in small steps, running the periodic callbacks like the real main loop and
// sampling every output after each step.
class Clock {
public:
	EngineTestHelper& eth;
	Recorder& rec;
	double nextFastUs;
	double nextSlowUs;

	Clock(EngineTestHelper& e, Recorder& r) : eth(e), rec(r) {
		nextFastUs = getTimeNowUs();
		nextSlowUs = getTimeNowUs();
	}

	void advanceTo(double tUs, int stepUs) {
		while (getTimeNowUs() < tUs) {
			int step = (int)std::min<double>(stepUs, tUs - getTimeNowUs());
			if (step < 1) {
				step = 1;
			}
			eth.moveTimeForwardAndInvokeEventsUs(step);
			double now = getTimeNowUs();
			if (now >= nextFastUs) {
				engine->periodicFastCallback();
				nextFastUs = now + 5000;
			}
			if (now >= nextSlowUs) {
				engine->periodicSlowCallback();
				nextSlowUs = now + 50000;
			}
			rec.sample();
		}
	}
};

// ---- signal sources ----------------------------------------------------------------------------------------------

// One engine cycle of NB crank (ch 1) and cam (ch 2) edges, degrees from a crank tooth, extracted from rusEFI's
// tests/trigger/resources/nb2-cranking-good.csv (real NB2 capture, 11 steady cycles averaged; crank spread 0.1 deg,
// cam spread ~4.5 deg from cranking speed ripple).
struct NbEdge {
	float angle;
	int channel;
	int level;
};
const NbEdge NB_CYCLE[] = {
	{0.0f, 1, 1}, {66.4f, 1, 0}, {70.0f, 1, 1}, {122.2f, 2, 0}, {157.6f, 2, 1}, {176.5f, 1, 0}, {180.0f, 1, 1},
	{246.4f, 1, 0}, {250.0f, 1, 1}, {356.5f, 1, 0}, {360.0f, 1, 1}, {426.4f, 1, 0}, {430.0f, 1, 1},
	{439.0f, 2, 0}, {476.2f, 2, 1}, {498.1f, 2, 0}, {516.7f, 2, 1}, {536.5f, 1, 0}, {540.0f, 1, 1},
	{606.4f, 1, 0}, {610.0f, 1, 1}, {716.5f, 1, 0},
};

int stepFor(float rpm) {
	// about a fifth of a degree per step
	float degUs = 1e6f / (rpm * 6);
	return std::max(1, (int)(degUs / 5));
}

// Plays rusEFI's NA CAS wheel (both channels) with the speed changing linearly from rpmFrom to rpmTo.
void runNa(Clock& clock, float rpmFrom, float rpmTo, int cycles) {
	TriggerWaveform& shape = engine->triggerCentral.triggerShape;
	TriggerEmulatorHelper emulator;
	double t = getTimeNowUs();
	double prevAngle = 0;
	double total = cycles * 720.0;
	for (int c = 0; c < cycles; c++) {
		for (size_t i = 0; i < shape.getSize(); i++) {
			double angle = (c + shape.wave.getSwitchTime(i)) * 720.0;
			double rpm = rpmFrom + (rpmTo - rpmFrom) * (prevAngle + angle) / 2 / total;
			t += (angle - prevAngle) * 1e6 / (6 * rpm);
			prevAngle = angle;
			clock.advanceTo(t, stepFor(rpm));
			emulator.handleEmulatorCallback(0, shape.wave, i);
		}
	}
}

void runNa(Clock& clock, float rpm, int cycles) {
	runNa(clock, rpm, rpm, cycles);
}

// Plays the captured NB crank+cam cycle with the speed changing linearly from rpmFrom to rpmTo.
void runNb(Clock& clock, float rpmFrom, float rpmTo, int cycles, bool invert = false) {
	double t = getTimeNowUs();
	double prevAngle = 0;
	double total = cycles * 720.0;
	float rpm = rpmFrom;
	for (int c = 0; c < cycles; c++) {
		for (const auto& e : NB_CYCLE) {
			double angle = c * 720.0 + e.angle;
			rpm = rpmFrom + (rpmTo - rpmFrom) * (prevAngle + angle) / 2 / total;
			t += (angle - prevAngle) * 1e6 / (6 * rpm);
			prevAngle = angle;
			clock.advanceTo(t, stepFor(rpm));
			bool level = (e.level != 0) ^ invert;
			if (e.channel == 1) {
				hwHandleShaftSignal(0, level, getTimeNowNt());
			} else {
				hwHandleVvtCamSignal(level, getTimeNowNt(), 0);
			}
		}
	}
	// finish the last cycle
	t += (total - prevAngle) * 1e6 / (6 * rpmTo);
	clock.advanceTo(t, stepFor(rpmTo));
}

void runNb(Clock& clock, float rpm, int cycles, bool invert = false) {
	runNb(clock, rpm, rpm, cycles, invert);
}

// ---- analysis ----------------------------------------------------------------------------------------------------

float wrap720(float a) {
	a = std::fmod(a, 720.0f);
	return a < 0 ? a + 720 : a;
}

float angleDiff(float a, float b) {
	float d = wrap720(a - b);
	return d > 360 ? d - 720 : d;
}

std::vector<float> anglesOf(const Probe& p, bool on) {
	std::vector<float> out;
	for (const auto& e : p.edges) {
		if (e.on == on && !std::isnan(e.angle)) {
			out.push_back(e.angle);
		}
	}
	return out;
}

int countEdges(const Probe& p, bool on) {
	int n = 0;
	for (const auto& e : p.edges) {
		n += e.on == on;
	}
	return n;
}

// mean on-time of a pin in ms
float meanPulseMs(const Probe& p) {
	double sum = 0;
	int n = 0;
	double start = -1;
	for (const auto& e : p.edges) {
		if (e.on) {
			start = e.tUs;
		} else if (start >= 0) {
			sum += e.tUs - start;
			n++;
			start = -1;
		}
	}
	return n ? (float)(sum / n / 1000) : 0;
}

std::string probePin(const std::string& n) {
	auto idx = [&](size_t prefix) { return n[prefix] - '1'; };
	if (n.rfind("coil", 0) == 0) return pinName(engineConfiguration->ignitionPins[idx(4)]);
	if (n.rfind("inj", 0) == 0) return pinName(engineConfiguration->injectionPins[idx(3)]);
	if (n == "fuelPump") return pinName(engineConfiguration->fuelPumpPin);
	if (n == "tach") return pinName(engineConfiguration->tachOutputPin);
	if (n == "cel") return pinName(engineConfiguration->malfunctionIndicatorPin);
	if (n == "fan") return pinName(engineConfiguration->fanPin);
	if (n == "fan2") return pinName(engineConfiguration->fan2Pin);
	if (n == "acRelay") return pinName(engineConfiguration->acRelayPin);
	if (n == "mainRelay") return pinName(engineConfiguration->mainRelayPin);
	if (n == "o2heater") return pinName(engineConfiguration->o2heaterPin);
	if (n == "alternator") return pinName(engineConfiguration->alternatorControlPin);
	if (n == "idleValve") return pinName(engineConfiguration->idle.solenoidPin);
	return "?";
}

void report(const char* what, float rpm, Recorder& rec) {
	for (auto& p : rec.probes) {
		printf("MIATA|%s|%s|%.0f|%s|%s|state=%d|on=%d|off=%d|pulse_ms=%.3f|angles_on=", yearName(g_year), what, rpm,
			p.name.c_str(), probePin(p.name).c_str(), p.last, countEdges(p, true), countEdges(p, false), meanPulseMs(p));
		for (float a : anglesOf(p, true)) {
			printf("%.1f,", a);
		}
		printf("|angles_off=");
		for (float a : anglesOf(p, false)) {
			printf("%.1f,", a);
		}
		printf("\n");
	}
}

// Expected wasted-spark firing: the coil-pack outputs fire at TDC of their two cylinders minus the advance.
// Cylinder TDC angles for firing order 1-3-4-2: cyl1 0, cyl3 180, cyl4 360, cyl2 540.
void checkSparks(Recorder& rec, int cycles, float rpm) {
	float adv1 = engine->engineState.timingAdvance[0];
	auto& ign1 = rec.get("coil1"); // ignitionPins[0] = IGN1 (PE1): coil pack 1&4
	auto& ign2 = rec.get("coil3"); // ignitionPins[2] = IGN2 (PE0): coil pack 2&3
	EXPECT_EQ(MIATA_IGN1, engineConfiguration->ignitionPins[0]);
	EXPECT_EQ(MIATA_IGN2, engineConfiguration->ignitionPins[2]);
	EXPECT_EQ(2 * cycles, countEdges(ign1, false)) << "IGN1 sparks @" << rpm;
	EXPECT_EQ(2 * cycles, countEdges(ign2, false)) << "IGN2 sparks @" << rpm;
	EXPECT_EQ(0, countEdges(rec.get("coil2"), false)) << "IGN3 must stay idle in wasted spark";
	EXPECT_EQ(0, countEdges(rec.get("coil4"), false)) << "IGN4 must stay idle in wasted spark";
	for (float a : anglesOf(ign1, false)) {
		float d = std::min(std::fabs(angleDiff(a, -adv1)), std::fabs(angleDiff(a, 360 - adv1)));
		EXPECT_LT(d, 1.5f) << "IGN1 spark at " << a << " (advance " << adv1 << ") @" << rpm;
	}
	for (float a : anglesOf(ign2, false)) {
		float d = std::min(std::fabs(angleDiff(a, 180 - adv1)), std::fabs(angleDiff(a, 540 - adv1)));
		EXPECT_LT(d, 1.5f) << "IGN2 spark at " << a << " (advance " << adv1 << ") @" << rpm;
	}
}

void checkInjectors(Recorder& rec, int cycles, float rpm) {
	bool batch = engineConfiguration->injectionMode == IM_BATCH;
	auto& i1 = rec.get("inj1");
	auto& i2 = rec.get("inj2");
	auto& i3 = rec.get("inj3");
	auto& i4 = rec.get("inj4");
	float duration = engine->engineState.injectionDuration;
	if (batch) {
		// 1989-93: two groups, each opening once per crank revolution
		EXPECT_EQ(2 * cycles, countEdges(i1, true)) << "INJ1 @" << rpm;
		EXPECT_EQ(2 * cycles, countEdges(i2, true)) << "INJ2 @" << rpm;
		// With JP1 / JP2 on PAIR (and on the 1989-93 motherboards rev 0.6 to 0.11) INJ4 is in parallel with INJ1
		// (harness 2U) and INJ3 with INJ2 (2V): each pair must switch together. Since 2026-11-15 the 1989-93 setting
		// is no shunt, one driver per wire, where this does not matter; the check stays for the boards that pair.
		for (auto [a, b, wire] : {std::tuple{&i1, &i4, "2U"}, std::tuple{&i2, &i3, "2V"}}) {
			ASSERT_EQ(a->edges.size(), b->edges.size()) << wire << " pair edge count @" << rpm;
			double worst = 0;
			for (size_t k = 0; k < a->edges.size(); k++) {
				EXPECT_EQ(a->edges[k].on, b->edges[k].on) << wire;
				worst = std::max(worst, std::fabs(a->edges[k].tUs - b->edges[k].tUs));
			}
			EXPECT_LE(worst, 5.0) << wire << ": the two drivers on one wire must switch within 5 us @" << rpm;
			printf("MIATA|%s|pair|%.0f|%s|%s+%s|edges=%zu|max_skew_us=%.1f\n", yearName(g_year), rpm, wire,
				a->name.c_str(), b->name.c_str(), a->edges.size(), worst);
		}
		// injectionDuration is per pulse; in batch mode rusEFI has already halved the fuel for the second pulse
		EXPECT_NEAR(meanPulseMs(i1), duration, 0.05);
		EXPECT_NEAR(meanPulseMs(i2), duration, 0.05);
		auto a1 = anglesOf(i1, true);
		auto a2 = anglesOf(i2, true);
		ASSERT_GE(a1.size(), 2u);
		ASSERT_GE(a2.size(), 2u);
		EXPECT_NEAR(std::fabs(angleDiff(a1[1], a1[0])), 360, 2) << "INJ1 opens every revolution";
		EXPECT_NEAR(std::fabs(angleDiff(a2[0], a1[0])), 180, 2) << "INJ2 is half a revolution from INJ1";
	} else {
		for (auto* p : {&i1, &i2, &i3, &i4}) {
			EXPECT_EQ(cycles, countEdges(*p, true)) << p->name << " once per cycle @" << rpm;
			EXPECT_NEAR(meanPulseMs(*p), duration, 0.05) << p->name;
		}
		// firing order 1-3-4-2: each injector 180 degrees after the previous one
		auto a1 = anglesOf(i1, true), a3 = anglesOf(i3, true), a4 = anglesOf(i4, true), a2 = anglesOf(i2, true);
		ASSERT_FALSE(a1.empty() || a2.empty() || a3.empty() || a4.empty());
		EXPECT_NEAR(wrap720(a3[0] - a1[0]), 180, 2);
		EXPECT_NEAR(wrap720(a4[0] - a1[0]), 360, 2);
		EXPECT_NEAR(wrap720(a2[0] - a1[0]), 540, 2);
	}
}

void runYear(engine_type_e year) {
	MiataEcu ecu(year);
	Recorder rec;
	Clock clock(ecu.eth, rec);
	// a moment with the key on before cranking (fuel pump prime, CEL bulb check)
	clock.advanceTo(getTimeNowUs() + 500000, 1000);
	report("key_on", 0, rec);
	EXPECT_EQ(1, rec.get("fuelPump").last) << "fuel pump primes at key-on";

	float prev = 250;
	for (float rpm : {250.0f, 900.0f, 3000.0f, 6500.0f}) {
		int cycles = 6;
		// accelerate at 700 rpm/s (pulling in a middle gear), then settle for 4 cycles. Harder acceleration makes
		// rusEFI log a trigger timing warning, see MiataLimits.TriggerTimingWarningVsAcceleration.
		int ramp = std::max(6, (int)((rpm - prev) / 700 * ((rpm + prev) / 2) / 120));
		if (isNb(year)) {
			runNb(clock, prev, rpm, ramp);
			runNb(clock, rpm, 4);
		} else {
			runNa(clock, prev, rpm, ramp);
			runNa(clock, rpm, 4);
		}
		prev = rpm;
		rec.clear();
		if (isNb(year)) {
			runNb(clock, rpm, cycles);
		} else {
			runNa(clock, rpm, cycles);
		}
		EXPECT_NEAR(Sensor::getOrZero(SensorType::Rpm), rpm, rpm * 0.02) << yearName(year);
		EXPECT_TRUE(engine->triggerCentral.triggerState.getShaftSynchronized());
		EXPECT_TRUE(engine->triggerCentral.triggerState.hasSynchronizedPhase()) << "full 720-degree phase @" << rpm;
		report("run", rpm, rec);
		{
			error_codes_set_s codes;
			getErrorCodes(&codes, nullptr);
			printf("MIATA|%s|codes|%.0f|count=%d|", yearName(year), rpm, (int)codes.count);
			for (size_t i = 0; i < codes.count; i++) {
				printf("%d,", (int)codes.error_codes[i]);
			}
			printf("\n");
		}
		if (rpm >= 500) { // above cranking, where spark/fuel follow the run tables
			checkSparks(rec, cycles, rpm);
			checkInjectors(rec, cycles, rpm);
			if (engineConfiguration->tachOutputPin != Gpio::Unassigned) {
				EXPECT_EQ(4 * cycles, countEdges(rec.get("tach"), true)) << "tach: 2 pulses per revolution";
			} else {      // 1989-95: the igniter drives the tachometer, the ECU output stays off
				EXPECT_EQ(0, countEdges(rec.get("tach"), true)) << "no tach output on 1989-95";
			}
			EXPECT_EQ(1, rec.get("fuelPump").last) << "fuel pump on while running";
			EXPECT_EQ(0, rec.get("cel").last) << "no check engine light on a clean run @" << rpm;
			if (engineConfiguration->o2heaterPin != Gpio::Unassigned) {
				EXPECT_EQ(1, rec.get("o2heater").last) << "O2 heater on while running";
			}
			if (engineConfiguration->alternatorControlPin != Gpio::Unassigned) {
				if (engineConfiguration->isAlternatorControlEnabled) {
					EXPECT_GT(countEdges(rec.get("alternator"), true), cycles) << "alternator field PWM running";
				} else {
					EXPECT_EQ(0, countEdges(rec.get("alternator"), true)) << "alternator control ships off: field not driven";
				}
			}
		}
	}

	printf("MIATA|%s|summary|0|warnings|count=%d|", yearName(year), (int)ecu.eth.recentWarnings()->getCount());
	for (size_t i = 0; i < ecu.eth.recentWarnings()->getCount(); i++) {
		printf("%d,", (int)ecu.eth.recentWarnings()->get(i).Code);
	}
	printf("|firmwareError=%d\n", hasFirmwareError());
	EXPECT_FALSE(hasFirmwareError()) << getCriticalErrorMessage();

	if (year == engine_type_e::MAZDA_MIATA_NB2) {
		EXPECT_TRUE(rec.get("mainRelay").last) << "2003-05 main relay held on";
	}
}

} // namespace

// ---- configuration: what each year's tune looks like -----------------------------------------------------------

void checkConfiguration(engine_type_e year) {
	MiataEcu ecu(year);
	bool nb = isNb(year);

	EXPECT_EQ(std::string("PB7"), pinName(Gpio::B7));
	// pins that are the same on every motherboard
	EXPECT_EQ(MIATA_IGN1, engineConfiguration->ignitionPins[0]);
	EXPECT_EQ(MIATA_IGN3, engineConfiguration->ignitionPins[1]);
	EXPECT_EQ(MIATA_IGN2, engineConfiguration->ignitionPins[2]);
	EXPECT_EQ(MIATA_IGN4, engineConfiguration->ignitionPins[3]);
	EXPECT_EQ(IM_WASTED_SPARK, engineConfiguration->ignitionMode);
	EXPECT_EQ(MIATA_INJ1, engineConfiguration->injectionPins[0]);
	EXPECT_EQ(MIATA_INJ2, engineConfiguration->injectionPins[1]);
	// every year: the fuel pump relay on the FP output (1989-93: cavity 2T has no wire; the airflow meter, which stays
	// plugged in, switches the pump as stock) and the boost driver on boost control
	EXPECT_EQ(MIATA_FP, engineConfiguration->fuelPumpPin);
	EXPECT_EQ(MIATA_BOOST, engineConfiguration->boostControlPin);
	// every year: the car's own Mazda air-temperature sensor (workshop manual tables), with the curve inside them
	EXPECT_NEAR(-20, engineConfiguration->iat.config.tempC_1, 0.01);
	EXPECT_NEAR(16000, engineConfiguration->iat.config.resistance_1, 1);
	EXPECT_NEAR(2450, engineConfiguration->iat.config.resistance_2, 1);
	EXPECT_NEAR(322, engineConfiguration->iat.config.resistance_3, 0.5);
	EXPECT_EQ(MIATA_FAN, engineConfiguration->fanPin);
	EXPECT_EQ(MIATA_LS7, engineConfiguration->fan2Pin);
	// both fans run with the A/C on every year, as on the stock cars
	EXPECT_EQ(fan_ac_mode_e::Relay, engineConfiguration->fan1AcMode);
	EXPECT_EQ(fan_ac_mode_e::Relay, engineConfiguration->fan2AcMode);
	EXPECT_EQ(MIATA_AC, engineConfiguration->acRelayPin);
	EXPECT_EQ(MIATA_CEL, engineConfiguration->malfunctionIndicatorPin);
	// 1989-95: harness 2I is the igniter's signal into the ECU (the igniter drives the tachometer), so no tach output
	if (year == engine_type_e::MAZDA_MIATA_NA6 || year == engine_type_e::MAZDA_MIATA_NA94) {
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->tachOutputPin);
	} else {
		EXPECT_EQ(MIATA_TACH, engineConfiguration->tachOutputPin);
	}
	// rev 0.10: card logging on SPI2; flex and nitrous ship off with no pin assigned
	EXPECT_TRUE(engineConfiguration->isSdCardEnabled);
	EXPECT_EQ(SPI_DEVICE_2, engineConfiguration->sdCardSpiDevice);
	EXPECT_EQ(MIATA_SD_CS, engineConfiguration->sdCardCsPin);
	EXPECT_EQ(MIATA_SD_SCK, engineConfiguration->spi2sckPin);
	EXPECT_EQ(MIATA_SD_MISO, engineConfiguration->spi2misoPin);
	EXPECT_EQ(MIATA_SD_MOSI, engineConfiguration->spi2mosiPin);
	EXPECT_EQ(Gpio::Unassigned, engineConfiguration->flexSensorPin);
	EXPECT_FALSE(engineConfiguration->nitrousControlEnabled);
	EXPECT_EQ(MIATA_IACV, engineConfiguration->idle.solenoidPin);
	EXPECT_EQ(MIATA_SW1, engineConfiguration->vehicleSpeedSensorInputPin);
	EXPECT_EQ(MIATA_SW2, engineConfiguration->acSwitch);
	EXPECT_EQ(MIATA_SW3, engineConfiguration->clutchDownPin);
	// every year's A/C and clutch switch closes to ground against R21 / R22: both inputs active low
	EXPECT_EQ(PI_PULLUP, engineConfiguration->acSwitchMode) << "rusEFI inverts the A/C input only for PI_PULLUP";
	EXPECT_EQ(PI_INVERTED_DEFAULT, engineConfiguration->clutchDownPinMode);
	// closed-loop idle may move the valve both ways around the open-loop position (rusEFI's 1989-95 presets pinned it
	// at +20 %: lower and upper limit both 20)
	EXPECT_LT(engineConfiguration->idleRpmPid.minValue, 0);
	EXPECT_GT(engineConfiguration->idleRpmPid.maxValue, 0);
	EXPECT_EQ(4, engineConfiguration->cylindersCount);
	EXPECT_EQ(FO_1_3_4_2, engineConfiguration->firingOrder);
	// protections: MAP fallback that follows the throttle, overboost cut, lambda protection, cold rev limit
	EXPECT_NEAR(30, config->mapEstimateTable[0][0], 1) << "closed throttle";
	EXPECT_GT(config->mapEstimateTable[MAP_EST_LOAD_COUNT - 1][0], 95) << "open throttle, low rpm";
	EXPECT_LE(config->mapEstimateTable[MAP_EST_LOAD_COUNT - 1][MAP_EST_RPM_COUNT - 1], 100.01f);
	EXPECT_NEAR(170, engineConfiguration->boostCutPressure, 0.1);
	EXPECT_TRUE(engineConfiguration->lambdaProtectionEnable);
	EXPECT_NEAR(0.15f, config->lambdaMaxDeviationTable[0][0], 0.011);
	EXPECT_TRUE(engineConfiguration->useCltBasedRpmLimit);
	EXPECT_EQ(engineConfiguration->rpmHardLimit, config->cltRevLimitRpm[3]) << "warm engine: the preset's limit";
	EXPECT_EQ(4000, config->cltRevLimitRpm[0]);

	// board facts
	EXPECT_NEAR(1.56f, engineConfiguration->analogInputDividerCoefficient, 1e-4);
	EXPECT_NEAR(5.853f, engineConfiguration->vbattDividerCoeff, 1e-3);
	EXPECT_EQ(MIATA_IN_VBATT, engineConfiguration->vbattAdcChannel);
	EXPECT_EQ(MIATA_IN_CLT, engineConfiguration->clt.adcChannel);
	EXPECT_EQ(MIATA_IN_IAT, engineConfiguration->iat.adcChannel);
	EXPECT_NEAR(2301.6f, engineConfiguration->clt.config.bias_resistor, 0.5) << "preset's 2.7k must be replaced";
	EXPECT_NEAR(2301.6f, engineConfiguration->iat.config.bias_resistor, 0.5);
	EXPECT_NEAR(4.262f, miataGetThermistorSupplyVoltage(MIATA_IN_CLT), 1e-3);
	EXPECT_NEAR(5.0f, miataGetThermistorSupplyVoltage(MIATA_IN_TPS), 1e-6);
	EXPECT_EQ(MT_CUSTOM, engineConfiguration->map.sensor.type) << "on-board MPX5700AP, not the preset's sensor";
	EXPECT_EQ(MIATA_IN_MAP, engineConfiguration->map.sensor.hwChannel);
	EXPECT_EQ(MIATA_IN_TPS, engineConfiguration->tps1_1AdcChannel);
	// PB12/PB13 (the CAN2 peripheral) as rusEFI's first bus, so default first-bus traffic has a device
	EXPECT_EQ(Gpio::B13, engineConfiguration->canTxPin);
	EXPECT_EQ(Gpio::B12, engineConfiguration->canRxPin);
	EXPECT_EQ(Gpio::Unassigned, engineConfiguration->can2TxPin);
	EXPECT_EQ(Gpio::Unassigned, engineConfiguration->can2RxPin);
	EXPECT_FALSE(engineConfiguration->widebandOnSecondBus);
	EXPECT_TRUE(engineConfiguration->enableAemXSeries);
	EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->afr.hwChannel) << "analog AFR together with the CAN wideband is a rusEFI critical error";
	EXPECT_TRUE(engineConfiguration->canReadEnabled && engineConfiguration->canWriteEnabled);

	// triggers
	if (nb) {
		EXPECT_EQ(trigger_type_e::TT_MIATA_VVT, engineConfiguration->trigger.type);
		EXPECT_EQ(MIATA_HALL1, engineConfiguration->triggerInputPins[0]);
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->triggerInputPins[1]);
		EXPECT_EQ(MIATA_HALL2, engineConfiguration->camInputs[0]);
		EXPECT_EQ(VVT_MIATA_NB, engineConfiguration->vvtMode[0]);
		EXPECT_TRUE(g_knockRequested) << "NB has a knock sensor (2F / 4M)";
	} else {
		EXPECT_EQ(trigger_type_e::TT_MAZDA_MIATA_NA, engineConfiguration->trigger.type);
		EXPECT_EQ(MIATA_HALL2, engineConfiguration->triggerInputPins[0]) << "NA primary = SGC (cam, 3G/4G)";
		EXPECT_EQ(MIATA_HALL1, engineConfiguration->triggerInputPins[1]) << "NA secondary = SGT (3E/4F)";
	}

	// base tune: every year starts from Miata fuel and ignition tables, not rusEFI's generic ones, and trims with the
	// on-board wideband
	EXPECT_TRUE(engineConfiguration->fuelClosedLoopCorrectionEnabled) << "closed-loop fuel from the on-board wideband";
	EXPECT_NEAR(10, engineConfiguration->stft.cellCfgs[ftRegionCruise].maxAdd, 0.01);
	EXPECT_NEAR(10, engineConfiguration->stft.cellCfgs[ftRegionCruise].maxRemove, 0.01);
	EXPECT_NEAR(10, engineConfiguration->stft.cellCfgs[ftRegionPower].maxAdd, 0.01);
	EXPECT_NEAR(5, engineConfiguration->stft.cellCfgs[ftRegionPower].maxRemove, 0.01) << "under load: lean out by 5 % at most";
	if (nb) {
		// rusEFI's NB tables (miata_nb_tune.cpp), [load][rpm]
		EXPECT_NEAR(700, config->veRpmBins[0], 0.5);
		EXPECT_NEAR(220, config->veLoadBins[15], 0.5);
		EXPECT_NEAR(35, config->veTable[0][0], 0.5) << "20 kPa, 700 rpm";
		EXPECT_NEAR(71, config->veTable[9][0], 0.5) << "85 kPa, 700 rpm";
		EXPECT_NEAR(250, config->ignitionLoadBins[15], 0.5);
		EXPECT_NEAR(14, config->ignitionTable[0][0], 0.5) << "25 kPa, 700 rpm";
		EXPECT_NEAR(1, config->ignitionTable[15][0], 0.5) << "250 kPa, 700 rpm: timing pulled under boost";
		EXPECT_NEAR(1.25f, engineConfiguration->injector.battLagCorrTable[0][6], 0.01) << "injector lag at 14 V";
		EXPECT_NEAR(27.5f, config->crankingCycleBaseFuel[0][0], 0.1);
		// VVT target table: 2001-05 only (30 kPa, 3000 rpm -> 20 degrees); the NB1 has no VVT
		EXPECT_NEAR(isNb2(year) ? 20 : 0, config->vvtTable1[0][3], 0.5);
	} else {
		// rusEFI's NA tables (setMapVeTable / miataNA_setIgnitionTable)
		EXPECT_NEAR(650, config->veRpmBins[0], 0.5);
		EXPECT_NEAR(128, config->veLoadBins[15], 0.5);
		EXPECT_NEAR(40, config->veTable[0][0], 0.5) << "20 kPa, 650 rpm";
		EXPECT_NEAR(250, config->ignitionLoadBins[15], 0.5);
		EXPECT_NEAR(15, config->ignitionTable[0][0], 0.5);
	}

	// year-specific outputs
	switch (year) {
	case engine_type_e::MAZDA_MIATA_NA6:
		EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->ignKeyAdcChannel) << "1C is the START signal, not ignition sense";
		EXPECT_EQ(IM_BATCH, engineConfiguration->injectionMode);
		EXPECT_EQ(MIATA_INJ3, engineConfiguration->injectionPins[2]) << "INJ3 shares 2V with INJ2";
		EXPECT_EQ(MIATA_INJ4, engineConfiguration->injectionPins[3]) << "INJ4 shares 2U with INJ1";
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->o2heaterPin);
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->alternatorControlPin);
		EXPECT_NEAR(1.6f, engineConfiguration->displacement, 0.01);
		break;
	case engine_type_e::MAZDA_MIATA_NA94:
		EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->ignKeyAdcChannel) << "1C is the START signal, not ignition sense";
		EXPECT_EQ(IM_SEQUENTIAL, engineConfiguration->injectionMode);
		EXPECT_EQ(MIATA_INJ3, engineConfiguration->injectionPins[2]);
		EXPECT_EQ(MIATA_INJ4, engineConfiguration->injectionPins[3]);
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->alternatorControlPin) << "94-95 ALT pin is the PRC solenoid";
		EXPECT_NEAR(1.8f, engineConfiguration->displacement, 0.05);
		break;
	case engine_type_e::MAZDA_MIATA_NA96:
		// no ignition-sense wire on this harness: a channel would read "key off" and cut fuel and spark
		EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->ignKeyAdcChannel);
		EXPECT_EQ(IM_SEQUENTIAL, engineConfiguration->injectionMode);
		EXPECT_EQ(MIATA_VVT, engineConfiguration->o2heaterPin) << "front O2 heater on 3M";
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->alternatorControlPin);
		break;
	case engine_type_e::MAZDA_MIATA_NB1:
		EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->ignKeyAdcChannel) << "no ignition-sense wire on NB1";
		EXPECT_EQ(IM_SEQUENTIAL, engineConfiguration->injectionMode);
		EXPECT_EQ(MIATA_VVT, engineConfiguration->o2heaterPin) << "front O2 heater on 1U";
		EXPECT_EQ(MIATA_ALT, engineConfiguration->alternatorControlPin);
		EXPECT_FALSE(engineConfiguration->isAlternatorControlEnabled) << "alternator control ships off until the field wire is checked";
		EXPECT_EQ(250, engineConfiguration->alternatorPwmFrequency) << "stock NB ECU field PWM";
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->vvtPins[0]);
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->mainRelayPin) << "MAINRLY drives VICS on NB1, not a relay";
		EXPECT_NEAR(256, engineConfiguration->injector.flow, 0.1);
		break;
	case engine_type_e::MAZDA_MIATA_NB2:
	case MIATA_NB2_2001_02:
		if (year == MIATA_NB2_2001_02) {
			EXPECT_EQ(EFI_ADC_NONE, engineConfiguration->ignKeyAdcChannel) << "2001-02: 4S not wired";
		} else {
			EXPECT_EQ(MIATA_IN_VIGN, engineConfiguration->ignKeyAdcChannel) << "2003-05: 4S ignition sense";
		}
		EXPECT_EQ(IM_SEQUENTIAL, engineConfiguration->injectionMode);
		EXPECT_EQ(MIATA_VVT, engineConfiguration->vvtPins[0]) << "OCV on 4R";
		EXPECT_EQ(Gpio::Unassigned, engineConfiguration->o2heaterPin);
		EXPECT_EQ(MIATA_ALT, engineConfiguration->alternatorControlPin);
		EXPECT_FALSE(engineConfiguration->isAlternatorControlEnabled) << "alternator control ships off until the field wire is checked";
		EXPECT_EQ(250, engineConfiguration->alternatorPwmFrequency) << "stock NB ECU field PWM";
		EXPECT_EQ(year == MIATA_NB2_2001_02 ? Gpio::Unassigned : MIATA_MAINRLY, engineConfiguration->mainRelayPin);
		EXPECT_NEAR(265, engineConfiguration->injector.flow, 0.1);
		break;
	default:
		FAIL();
	}

	// the dump that tools/sim_report.py checks against the harness maps
	printf("MIATA|%s|config|0|pins|", yearName(year));
	printf("ign=%s,%s,%s,%s|", pinName(engineConfiguration->ignitionPins[0]).c_str(), pinName(engineConfiguration->ignitionPins[1]).c_str(),
		pinName(engineConfiguration->ignitionPins[2]).c_str(), pinName(engineConfiguration->ignitionPins[3]).c_str());
	printf("inj=%s,%s,%s,%s|", pinName(engineConfiguration->injectionPins[0]).c_str(), pinName(engineConfiguration->injectionPins[1]).c_str(),
		pinName(engineConfiguration->injectionPins[2]).c_str(), pinName(engineConfiguration->injectionPins[3]).c_str());
	printf("trigger=%s,%s|cam=%s|", pinName(engineConfiguration->triggerInputPins[0]).c_str(),
		pinName(engineConfiguration->triggerInputPins[1]).c_str(), pinName(engineConfiguration->camInputs[0]).c_str());
	printf("fuelPump=%s|fan=%s|fan2=%s|acRelay=%s|cel=%s|tach=%s|idle=%s|mainRelay=%s|alternator=%s|o2heater=%s|vvt=%s|boost=%s|",
		pinName(engineConfiguration->fuelPumpPin).c_str(), pinName(engineConfiguration->fanPin).c_str(),
		pinName(engineConfiguration->fan2Pin).c_str(), pinName(engineConfiguration->acRelayPin).c_str(),
		pinName(engineConfiguration->malfunctionIndicatorPin).c_str(), pinName(engineConfiguration->tachOutputPin).c_str(),
		pinName(engineConfiguration->idle.solenoidPin).c_str(), pinName(engineConfiguration->mainRelayPin).c_str(),
		pinName(engineConfiguration->alternatorControlPin).c_str(), pinName(engineConfiguration->o2heaterPin).c_str(),
		pinName(engineConfiguration->vvtPins[0]).c_str(), pinName(engineConfiguration->boostControlPin).c_str());
	printf("ignKey=%s|", engineConfiguration->ignKeyAdcChannel == MIATA_IN_VIGN ? "VIGN" : "-");
	printf("vss=%s|acSwitch=%s|clutch=%s|mode=%s\n", pinName(engineConfiguration->vehicleSpeedSensorInputPin).c_str(),
		pinName(engineConfiguration->acSwitch).c_str(), pinName(engineConfiguration->clutchDownPin).c_str(),
		engineConfiguration->injectionMode == IM_BATCH ? "batch" : "sequential");
}


#define MIATA_YEAR_TESTS(name, type) \
	TEST(MiataYear, Configuration_##name) { checkConfiguration(engine_type_e::type); } \
	TEST(MiataYear, Running_##name) { runYear(engine_type_e::type); }

MIATA_YEAR_TESTS(NA6_1989_93, MAZDA_MIATA_NA6)
MIATA_YEAR_TESTS(NA8_1994_95, MAZDA_MIATA_NA94)
MIATA_YEAR_TESTS(NA8_1996_97, MAZDA_MIATA_NA96)
MIATA_YEAR_TESTS(NB1_1999_2000, MAZDA_MIATA_NB1)
MIATA_YEAR_TESTS(NB2_2003_05, MAZDA_MIATA_NB2)

TEST(MiataYear, Configuration_NB2_2001_02) { checkConfiguration(MIATA_NB2_2001_02); }
TEST(MiataYear, Running_NB2_2001_02) { runYear(MIATA_NB2_2001_02); }

// rusEFI re-applies the year preset from the stored engine type alone: after a firmware update that changes the
// settings layout (flash_main.cpp, "preserving engine type") and on the console's resetconfig / rewriteconfig. Both NB2
// variants must come back as themselves. Before 2001-02 had its own engine type, a 2001-02 tune was stored as
// MAZDA_MIATA_NB2 and came back as 2003-05: ignition sense on its unwired 4S, so "key off" and no fuel or spark.
TEST(MiataYear, Nb2VariantSurvivesResetFromStoredType) {
	for (auto year : {MIATA_NB2_2001_02, engine_type_e::MAZDA_MIATA_NB2}) {
		MiataEcu ecu(year);
		engine_type_e stored = engineConfiguration->engineType;
		EXPECT_EQ(year, stored) << yearName(year);
		// the reset sees nothing but the stored type: the hook applies whatever g_year holds
		g_year = stored;
		resetConfigurationExt(boardCallback, static_cast<engine_type_e>(200));
		bool early = year == MIATA_NB2_2001_02;
		EXPECT_EQ(early ? EFI_ADC_NONE : MIATA_IN_VIGN, engineConfiguration->ignKeyAdcChannel) << yearName(year);
		EXPECT_EQ(early ? Gpio::Unassigned : MIATA_MAINRLY, engineConfiguration->mainRelayPin) << yearName(year);
	}
}

// ---- parking of unused output control pins -------------------------------------------------------------------------

TEST(MiataParking, CoversEveryOutputControlPinOnce) {
	std::set<int> pins;
	for (Gpio pin : miataParkedPins) {
		pins.insert(static_cast<int>(pin));
	}
	EXPECT_EQ(MIATA_PARKED_PIN_COUNT, pins.size()) << "a pin is listed twice";
	for (Gpio pin : {MIATA_IGN1, MIATA_IGN2, MIATA_IGN3, MIATA_IGN4, MIATA_INJ1, MIATA_INJ2, MIATA_INJ3, MIATA_INJ4, MIATA_IACV,
			MIATA_VVT, MIATA_BOOST, MIATA_ALT, MIATA_FP, MIATA_MAINRLY, MIATA_AC, MIATA_FAN, MIATA_CEL, MIATA_TACH, MIATA_LS7}) {
		EXPECT_EQ(1u, pins.count(static_cast<int>(pin))) << pinName(pin);
	}
	EXPECT_EQ(0u, pins.count(static_cast<int>(MIATA_DRV_EN))) << "the driver enable is the board's own output";
}

TEST(MiataParking, OnlyUnownedPinsThatAreNotPulledDown) {
	// moder: 0 input, 1 output, 2 alternate, 3 analog; pupdr: 0 none, 1 pull-up, 2 pull-down
	EXPECT_TRUE(miataPinNeedsParking(nullptr, 0, 1)) << "as rusEFI leaves a pin it releases";
	EXPECT_TRUE(miataPinNeedsParking(nullptr, 0, 0));
	EXPECT_TRUE(miataPinNeedsParking(nullptr, 1, 0)) << "left as an output";
	EXPECT_FALSE(miataPinNeedsParking(nullptr, 0, 2)) << "already parked: nothing to write";
	for (uint32_t moder = 0; moder < 4; moder++) {
		for (uint32_t pupdr = 0; pupdr < 3; pupdr++) {
			EXPECT_FALSE(miataPinNeedsParking("Coil 1", moder, pupdr)) << "in use: never touched";
		}
	}
}

// rusEFI's own pin bookkeeping decides: with a year's tune loaded all four coil pins are in use and stay untouched; one
// taken out of the tune is parked, and put back it is in use again.
static const char* pinOwner(Gpio pin) {
	return getBrainUsedPin(brainPin_to_index(pin));   // getPinFunction() is left out of the unit-test build
}

TEST(MiataParking, FollowsIgnitionPinOwnership) {
	const uint32_t input = 0, output = 1, none = 0, pullUp = 1;
	for (auto year : {engine_type_e::MAZDA_MIATA_NA6, engine_type_e::MAZDA_MIATA_NA96, engine_type_e::MAZDA_MIATA_NB2}) {
		MiataEcu ecu(year);
		ScopedPinOwnershipForUnitTest ownership;
		OutputPin coils[4];
		for (int i = 0; i < 4; i++) {
			coils[i].initPin("coil", engineConfiguration->ignitionPins[i]);
			EXPECT_FALSE(miataPinNeedsParking(pinOwner(engineConfiguration->ignitionPins[i]), output, none))
				<< yearName(year) << " coil " << i + 1;
		}
		Gpio released = engineConfiguration->ignitionPins[1];
		coils[1].deInit();
		EXPECT_TRUE(miataPinNeedsParking(pinOwner(released), input, pullUp)) << pinName(released);
		for (int i : {0, 2, 3}) {
			EXPECT_FALSE(miataPinNeedsParking(pinOwner(engineConfiguration->ignitionPins[i]), output, none));
		}
		coils[1].initPin("coil", released);
		EXPECT_FALSE(miataPinNeedsParking(pinOwner(released), output, none)) << "in use again";
		for (auto& c : coils) {
			c.deInit();
		}
	}
}

// ---- real captures ------------------------------------------------------------------------------------------------

TEST(MiataRealCapture, NaCasCrankingAllNaYears) {
	for (auto year : {engine_type_e::MAZDA_MIATA_NA6, engine_type_e::MAZDA_MIATA_NA94, engine_type_e::MAZDA_MIATA_NA96}) {
		MiataEcu ecu(year);
		engineConfiguration->alwaysInstantRpm = true;
		CsvReader reader(2, /* vvtCount */ 0);
		// this capture has the first trigger channel in the second column (see rusEFI's own NA cranking test)
		reader.open("tests/trigger/resources/cranking_na_3.csv", REVERSE_ORDER);
		while (reader.haveMore()) {
			reader.processLine(&ecu.eth);
		}
		EXPECT_TRUE(engine->triggerCentral.triggerState.getShaftSynchronized()) << yearName(year);
		// rusEFI's own NA6 test ends this capture at 191 rpm
		EXPECT_NEAR(191, Sensor::getOrZero(SensorType::Rpm), 2) << yearName(year);
		printf("MIATA|%s|capture_na|%d|warnings|count=%d\n", yearName(year), (int)Sensor::getOrZero(SensorType::Rpm),
			(int)ecu.eth.recentWarnings()->getCount());
	}
}

TEST(MiataRealCapture, Nb2CrankAndCamBothNbYears) {
	for (auto year : {engine_type_e::MAZDA_MIATA_NB1, engine_type_e::MAZDA_MIATA_NB2}) {
		MiataEcu ecu(year);
		engineConfiguration->alwaysInstantRpm = true;
		CsvReader reader(1, /* vvtCount */ 1);
		reader.open("tests/trigger/resources/nb2-cranking-good.csv");
		while (reader.haveMore()) {
			reader.processLine(&ecu.eth);
		}
		EXPECT_TRUE(engine->triggerCentral.triggerState.hasSynchronizedPhase()) << yearName(year);
		// rusEFI's Hellen NB2 preset reads 4.26 deg VVT and 876 rpm from this capture; ours must agree
		EXPECT_NEAR(876, Sensor::getOrZero(SensorType::Rpm), 2) << yearName(year);
		EXPECT_NEAR(4.26f, engine->triggerCentral.getVVTPosition(0, 0), 0.1) << yearName(year);
		printf("MIATA|%s|capture_nb2|%d|vvt=%.2f\n", yearName(year), (int)Sensor::getOrZero(SensorType::Rpm),
			engine->triggerCentral.getVVTPosition(0, 0));
	}
}

// Our hall inputs are non-inverting; check what happens if the car's sensor polarity is the other way round.
TEST(MiataRealCapture, NbInvertedPolarityNeedsTheInvertSetting) {
	MiataEcu ecu(engine_type_e::MAZDA_MIATA_NB2);
	Recorder rec;
	Clock clock(ecu.eth, rec);
	runNb(clock, 900, 16, /* invert */ true);
	bool syncedInverted = engine->triggerCentral.triggerState.hasSynchronizedPhase();
	printf("MIATA|2001-05|inverted_signal|900|phase_sync=%d|rpm=%.0f\n", syncedInverted, Sensor::getOrZero(SensorType::Rpm));
}

// Rev limiter: every preset sets 7200 rpm; fuel and spark must be cut above it and come back below it.
TEST(MiataLimits, RevLimiter) {
	for (auto year : {engine_type_e::MAZDA_MIATA_NA6, engine_type_e::MAZDA_MIATA_NA94, engine_type_e::MAZDA_MIATA_NA96,
			engine_type_e::MAZDA_MIATA_NB1, engine_type_e::MAZDA_MIATA_NB2}) {
		MiataEcu ecu(year);
		Recorder rec;
		Clock clock(ecu.eth, rec);
		if (isNb(year)) {
			runNb(clock, 7600, 12);
		} else {
			runNa(clock, 7600, 12);
		}
		rec.clear();
		if (isNb(year)) {
			runNb(clock, 7600, 6);
		} else {
			runNa(clock, 7600, 6);
		}
		int pulses = 0;
		for (int i = 1; i <= 4; i++) {
			// only injectors with a pin reach the harness
			if (engineConfiguration->injectionPins[i - 1] != Gpio::Unassigned) {
				pulses += countEdges(rec.get("inj" + std::to_string(i)), true);
			}
		}
		float rpm = Sensor::getOrZero(SensorType::Rpm);
		int sparks = countEdges(rec.get("coil1"), false) + countEdges(rec.get("coil3"), false);
		// rusEFI's default also cuts spark at the hard limit (cutSparkOnHardLimit)
		EXPECT_EQ(0, sparks) << yearName(year);
		// still synced, so the silence is the limiter and not lost sync...
		EXPECT_NEAR(7600, rpm, 150) << yearName(year);
		// ...and fuel and spark come back below the limit
		if (isNb(year)) {
			runNb(clock, 7600.0f, 6500.0f, 40);
		} else {
			runNa(clock, 7600.0f, 6500.0f, 40);
		}
		rec.clear();
		if (isNb(year)) {
			runNb(clock, 6500, 6);
		} else {
			runNa(clock, 6500, 6);
		}
		int pulsesBelow = 0;
		for (int i = 1; i <= 4; i++) {
			if (engineConfiguration->injectionPins[i - 1] != Gpio::Unassigned) {
				pulsesBelow += countEdges(rec.get("inj" + std::to_string(i)), true);
			}
		}
		int sparksBelow = countEdges(rec.get("coil1"), false) + countEdges(rec.get("coil3"), false);
		printf("MIATA|%s|revlimit|7600|rpm=%.0f|sparks=%d|injector_pulses=%d|at6500_sparks=%d|at6500_pulses=%d\n",
			yearName(year), rpm, sparks, pulses, sparksBelow, pulsesBelow);
		EXPECT_GT(sparksBelow, 0) << yearName(year);
		EXPECT_GT(pulsesBelow, 0) << yearName(year);
		EXPECT_EQ(0, pulses) << "fuel must be cut at 7600 rpm with a 7200 rpm limit, " << yearName(year);
	}
}

// rusEFI warns (code 9007/9008) when a trigger tooth lands >10 degrees from where the previous tooth's speed predicted
// it. That depends on how hard the engine accelerates, not on the board: measure it for both trigger types.
TEST(MiataLimits, TriggerTimingWarningVsAcceleration) {
	for (auto year : {engine_type_e::MAZDA_MIATA_NA6, engine_type_e::MAZDA_MIATA_NB2}) {
		for (int rampCycles : {10, 20, 40, 80, 160}) {
			MiataEcu ecu(year);
			Recorder rec;
			Clock clock(ecu.eth, rec);
			auto run = [&](float a, float b, int n) {
				if (isNb(year)) {
					runNb(clock, a, b, n);
				} else {
					runNa(clock, a, b, n);
				}
			};
			run(250, 250, 6);
			run(250, 900, 20);
			run(900, 900, 10);
			double t0 = getTimeNowUs();
			run(900, 3000, rampCycles);
			double seconds = (getTimeNowUs() - t0) / 1e6;
			run(3000, 3000, 6);
			bool early = false;
			auto* w = ecu.eth.recentWarnings();
			for (size_t i = 0; i < w->getCount(); i++) {
				early |= w->get(i).Code == ObdCode::CUSTOM_PRIMARY_BAD_TOOTH_TIMING_EARLY;
			}
			printf("MIATA|%s|accel|%.0f|rpm_per_s=%.0f|bad_tooth_warning=%d\n", yearName(year), 3000.0,
				2100 / seconds, early);
		}
	}
}

// Without the board's warning expiry (miataPeriodicSlowCallback) and with no TunerStudio polling, does the NB start-up
// warning keep the check engine light on? Documents why the board installs that callback.
TEST(MiataLimits, CelAfterNbStartWithAndWithoutWarningExpiry) {
	for (bool expiry : {false, true}) {
		MiataEcu ecu(engine_type_e::MAZDA_MIATA_NB2);
		if (!expiry) {
			custom_board_periodicSlowCallback.reset();
		}
		Recorder rec;
		Clock clock(ecu.eth, rec);
		runNb(clock, 250, 6);
		runNb(clock, 250.0f, 900.0f, 20);
		runNb(clock, 900.0f, 120); // ~16 s of idle
		printf("MIATA|2001-05|cel_after_start|900|warning_expiry=%d|cel=%d\n", expiry, rec.get("cel").last);
		if (expiry) {
			EXPECT_EQ(0, rec.get("cel").last) << "CEL must go out once the start-up warning has expired";
		}
	}
}

// rusEFI cuts all fuel at 96 % injector duty for 0.5 s or 110 % at once, and lets go only when the driver lifts. The base
// tune must not get there on a stock engine: full throttle at sea level, warm engine, cold air, up to the red line.
TEST(MiataLimits, FullThrottleStaysUnderTheInjectorDutyCut) {
	for (auto year : {engine_type_e::MAZDA_MIATA_NA6, engine_type_e::MAZDA_MIATA_NA94, engine_type_e::MAZDA_MIATA_NA96,
			engine_type_e::MAZDA_MIATA_NB1, MIATA_NB2_2001_02, engine_type_e::MAZDA_MIATA_NB2}) {
		MiataEcu ecu(year);
		engineConfiguration->fuelAlgorithm = engine_load_mode_e::LM_SPEED_DENSITY;
		for (float rpm : {4000.0f, 5000.0f, 5500.0f, 6000.0f, 6500.0f, 7000.0f, 7150.0f}) {
			Sensor::setMockValue(SensorType::Rpm, rpm);
			Sensor::setMockValue(SensorType::Map, 100);
			Sensor::setMockValue(SensorType::Iat, 25);
			Sensor::setMockValue(SensorType::Clt, 90);
			Sensor::setMockValue(SensorType::BatteryVoltage, 13.8);
			Sensor::setMockValue(SensorType::Tps1, 100);
			Sensor::setMockValue(SensorType::DriverThrottleIntent, 100);
			engine->rpmCalculator.setRpmValue(rpm);
			for (int i = 0; i < 3; i++) {
				engine->module<InjectorModelPrimary>().unmock().updateState();
				engine->engineState.sd.tChargeK = 0;   // skip the charge temperature's rate limit
				engine->periodicFastCallback();
			}
			float duty = getInjectorDutyCycle(rpm);
			printf("full throttle %s %.0f rpm: duty %.1f %%, VE %.1f %%\n", yearName(year), rpm, duty, (float)engine->engineState.currentVe);
			EXPECT_LT(duty, 94) << yearName(year) << " at " << rpm << " rpm";
			if (!isNb(year)) {
				EXPECT_GT(engine->engineState.currentVe, 95) << yearName(year) << " at " << rpm << " rpm: the trimmed table must stay on the rich side";
			}
		}
	}
}
