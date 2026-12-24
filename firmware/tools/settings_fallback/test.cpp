// See run.sh. under_test.inc is validatePersistentState(), readConfiguration() and readFromFlash() from rusEFI's
// flash_main.cpp, unchanged; everything they call is a small stand-in here. The two copies are plain memory.
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <functional>
#include <string>
#include <vector>

enum class StorageStatus { Ok, CrcFailed, IncompatibleVersion, NotSupported, NotFound, NotAvailable, Failed };
enum StorageItemId { EFI_SETTINGS_RECORD_ID, EFI_SETTINGS_BACKUP_RECORD_ID };
enum class ObdCode { CUSTOM_ERR_FLASH_CRC_FAILED };
using engine_type_e = int;
constexpr int FLASH_DATA_VERSION = 2;                 // this firmware's settings layout; 1 is the older firmware's
constexpr engine_type_e DEFAULT_ENGINE_TYPE = 34;     // MAZDA_MIATA_NA6 (1989-93), as board.mk sets it

struct engine_configuration_s { engine_type_e engineType; int byFirmwareVersion; uint8_t tune[2000]; };
struct persistent_config_container_s {
	int version;
	int size;
	engine_configuration_s persistentConfiguration;
	uint32_t crc;
	uint32_t getCrc() const {
		uint32_t c = 0xFFFFFFFF;
		auto p = reinterpret_cast<const uint8_t*>(&persistentConfiguration);
		for (size_t i = 0; i < sizeof(persistentConfiguration); i++) {
			c ^= p[i];
			for (int k = 0; k < 8; k++) c = (c >> 1) ^ (0xEDB88320 & -(c & 1));
		}
		return ~c;
	}
};
static persistent_config_container_s persistentState;
static engine_configuration_s* engineConfiguration = &persistentState.persistentConfiguration;
struct Engine { void preCalculate() {} } theEngine, *engine = &theEngine;

static persistent_config_container_s flash[2];
static StorageStatus storageRead(StorageItemId id, uint8_t* ptr, size_t size) {
	memcpy(ptr, &flash[id == EFI_SETTINGS_RECORD_ID ? 0 : 1], size);
	return StorageStatus::Ok;
}
static int resetTo;                                   // engine type the settings were reset to, -1: not reset
static void resetConfigurationExt(engine_type_e type) { resetTo = type; engineConfiguration->engineType = type; }
static void applyNonPersistentConfiguration() {}
static int getRusEfiVersion() { return 0; }
static void efiPrintf(const char*, ...) {}
static void warning(ObdCode, const char*) {}

#include "under_test.inc"

using Copy = persistent_config_container_s;
static Copy make(int version, engine_type_e type) {
	Copy c{};
	c.version = version;
	c.size = sizeof(Copy);
	c.persistentConfiguration.engineType = type;
	memset(c.persistentConfiguration.tune, 0x5A, sizeof(c.persistentConfiguration.tune));
	c.crc = c.getCrc();
	return c;
}
static Copy erased() { Copy c; memset(&c, 0xFF, sizeof(c)); return c; }
static Copy cutShort(Copy c) {                        // power lost half way through the write
	memset(reinterpret_cast<uint8_t*>(&c) + sizeof(c) / 2, 0xFF, sizeof(c) - sizeof(c) / 2);
	return c;
}
static Copy damaged(Copy c) { c.persistentConfiguration.tune[100] ^= 1; c.persistentConfiguration.engineType = 99; return c; }

int main() {
	const int NEW = FLASH_DATA_VERSION, OLD = 1, NB2 = 69, NB1 = 83, NA6 = DEFAULT_ENGINE_TYPE, KEPT = -1;
	struct { const char* name; Copy first, second; int reset, type; } cases[] = {
		{"both copies valid",                                make(NEW, NB2), make(NEW, NB2), KEPT, NB2},
		{"first valid, second cut short",                    make(NEW, NB2), cutShort(make(NEW, NB2)), KEPT, NB2},
		{"first valid, second old version",                  make(NEW, NB2), make(OLD, NB1), KEPT, NB2},
		{"first damaged, second valid",                      damaged(make(NEW, NB1)), make(NEW, NB2), KEPT, NB2},
		{"first erased, second valid",                       erased(), make(NEW, NB2), KEPT, NB2},
		{"first damaged, second old version (MCU-11)",       damaged(make(NEW, NB1)), make(OLD, NB2), NB2, NB2},
		{"first cut short, second old version (MCU-11)",     cutShort(make(NEW, NB2)), make(OLD, NB2), NB2, NB2},
		{"first erased, second old version (MCU-11)",        erased(), make(OLD, NB2), NB2, NB2},
		{"both old version",                                 make(OLD, NB2), make(OLD, NB2), NB2, NB2},
		{"both old version, different years: first is newer", make(OLD, NB2), make(OLD, NB1), NB2, NB2},
		{"first old version, second damaged",                make(OLD, NB2), damaged(make(OLD, NB2)), NB2, NB2},
		{"first old version, second erased",                 make(OLD, NB2), erased(), NB2, NB2},
		{"both blank (new board)",                           erased(), erased(), NA6, NA6},
		{"both damaged",                                     damaged(make(NEW, NB2)), damaged(make(NEW, NB2)), NA6, NA6},
	};
	int fails = 0;
	for (auto& c : cases) {
		flash[0] = c.first;
		flash[1] = c.second;
		memset(&persistentState, 0, sizeof(persistentState));
		resetTo = KEPT;
		readFromFlash();
		bool ok = resetTo == c.reset && engineConfiguration->engineType == c.type;
		fails += !ok;
		printf("%s  %-52s %s, engine type %d (expected %d)\n", ok ? "PASS" : "FAIL", c.name,
			resetTo == KEPT ? "stored tune kept" : "tune reset      ", engineConfiguration->engineType, c.type);
	}
	printf("%d of %zu failed\n", fails, sizeof(cases) / sizeof(cases[0]));
	return fails ? 1 : 0;
}
