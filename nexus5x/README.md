# Nexus 5X: hardware and Linux prospects

**Assessed December 30, 2026. Working baseline: Google's final stock Android.
No LineageOS installation or mainline Linux boot has been attempted on this unit.**

This is a dated, evidence-based handoff for a Google/LG **Nexus 5X**, codename
**bullhead**, model **LGH790**. It is not the Nexus 5 (`hammerhead`) or Nexus 6P
(`angler`). Those devices' images and hardware results are not interchangeable.

**Bottom line:** this is a much better starting point than the
[HTC EVO 3D](../htcevo3d/), with ARM64, an upstream board DT and an experimental
mainline-based kernel package. It is still **not a demonstrated modern-Linux
touch appliance**. Display, networking, complete power management and useful
boot observation require more than selecting an existing DTS.

This initial report does not install an OS or constitute instructions to flash
the phone. Raw device records and firmware stay in the owner's private archive.

## Intended use and evidence labels

The target is a powered network-connected appliance: an LVGL-like 2D interface
with touch, Wi-Fi or USB networking, perhaps USB peripherals, and optionally
speaker/microphone support for a server-backed voice satellite. Cellular,
fingerprint, cameras, video acceleration and 3D graphics are not prerequisites.

Evidence in this page is deliberately separated:

- **Live:** queried from this actual stock phone. A driver or service name does
  not prove a chip's revision or a successful end-to-end hardware test.
- **Vendor:** described in the LG/Qualcomm-derived Android kernel. This is
  useful wiring, command and policy evidence, not proof it works in mainline.
- **Upstream:** a driver, binding or DT node exists in the checked Linux
  source. Missing board integration can still prevent operation.
- **Related/experimental:** a wiki, external patch or maintainer reports work;
  not reproduced here.
- **Unverified:** an explicit gap, not a declaration of physical impossibility.

Stock activity has demonstrated boot, display and USB ADB communication. The
owner used Google's built-in updater successfully through several releases.
No Wi-Fi throughput, camera capture, microphone recording, GPU benchmark,
OTG or suspend endurance test was performed during this inventory.

[TOC]

## This unit and its preserved baseline

| Item | Confirmed result |
| --- | --- |
| Model / board | Nexus 5X, LGH790; `bullhead`; Qualcomm SoC ID 251 |
| CPU | Snapdragon 808 / MSM8992: four Cortex-A53 plus two Cortex-A57 ARM64 cores |
| Live CPU state | **Six present and all six online** on December 30. Earlier idle snapshots showed only four online; that alone was not a failed-core diagnosis. |
| GPU | Live renderer: Qualcomm **Adreno 418**, OpenGL ES 3.2; SurfaceFlinger reports approximately 60 Hz |
| RAM | Nominal **2 GB**; stock reports `MemTotal: 1858336 kB` after reservations |
| Storage | Model family has 16/32 GB eMMC 5.0. This unit's capacity and commercial part number were not established by the unprivileged query. |
| Current Android | **8.1.0, OPM7.181205.001**, security patch **2018-12-05** |
| Current kernel | Vendor **3.10.73-g89fd15db99aa** |
| Bootloader / radio | **BHZ32c** / **M8994F-2.6.42.5.03** |
| Security state | Bootloader **locked**; verified-boot property **green**. USB debugging authorization is not bootloader unlocking. |
| Battery | Nominal 2,700 mAh internal replaceable pack; stock reports capacity and temperature. Reached 100% after charging; pack condition/capacity not independently measured. |
| Installed alternatives | None. The final Google build satisfies the checked unofficial Lineage build's firmware prerequisite, not its complete installation requirements. |
| Native Linux testing | None on this unit; no kernel, boot or recovery partition was replaced |

### Revision discrepancy: retain both observations

Fastboot's `version-hardware` and Android's revision property report
**`rev_1.0`**, but the running Android DT reports **`qcom,board-id = <0xb64 0>`**.
The [upstream revision-1.0 file][rev10] uses `0xa64`; the
[revision-1.01 file][rev101] uses `0xb64`.

The [device wiki][device-wiki] explicitly documents this discrepancy on stock
phones. The experimental package now offers both revisions, and its
[September 2026 change][revision-change] says revision 1.0 will not boot the
1.01 DTS. Consequently **DT selection is still a test prerequisite**, not
resolved merely by reading the Android board ID or the marketing model.

## Three different software support stories

| Stack | What it provides | Limits |
| --- | --- | --- |
| Final Google Android 8.1 | Existing vendor 3.10 kernel, Android drivers/services, firmware and phone UI | Last official security patch is December 2018. "Final official" does not mean currently secure. |
| Unofficial LineageOS 22.2 / Android 15 | The [checked release][lineage-release] reports many functional phone features and selected kernel backports | Still vendor **3.10-based**, with old vendor blobs/firmware. Maintainer-reported tests are not local tests. The checked release runs 64-bit-only apps; that is a build choice, not this CPU's hardware limit. |
| Experimental native Linux | Existing mainline DT and a **6.16** kernel package for the MSM8992/MSM8994 family | Partial integration, not Android hardware support carried forward automatically; GUI, networking and safe autonomous charging not demonstrated here |

[Official Lineage support][lineage-official] ended with historical releases;
the Android 15 build is a separate unofficial project. The Nexus 5X is not a
supported [GrapheneOS device][graphene]. Neither project is being installed or
fully evaluated by this hardware-documentation task.

A Linux chroot under Android would retain Android's kernel and device services.
That is different from booting a new kernel. A working Android VNC client is
also different from running a native mainline display/audio stack.

## What mainline actually contains

The source baseline inspected here is **Linux v7.4**, commit
`87b69755cfd30f028f8f8822a7f1ea88036f7d88`. The linked
[Nexus DT][board-mainline] includes MSM8992, PM8994 and PMI8994 descriptions,
memory reservations, UART, regulator configuration and enabled eMMC.
The [MSM8992 file][soc8992] inherits the [MSM8994 platform description][soc8994],
removing the two extra A57 cores and adapting relevant clock/pin controllers.

This includes useful GIC/timer, TLMM, clock/RPM, SPMI, I2C/SPI/UART, storage,
USB-controller and power-domain foundations. It does **not** contain a complete
Nexus 5X display/GPU, PCIe Wi-Fi, touch or sensor-hub integration.

One CPU caveat is particularly important: the phone DT removes the PSCI node
because the firmware does not support PSCI, while the inherited CPU nodes
specify PSCI as their enable method. Historical upstream bring-up demonstrated
one CPU. **Six cores running in Android does not establish six-core mainline
support, cpufreq, thermal control or suspend.**

### What the experimental package adds

The checked [kernel recipe][kernel-package] is **6.16-r1**, not the latest
upstream kernel. It starts with upstream Linux 6.16 and applies one listed
extra patch, **Nexus 6P/angler regulator settings**. It is not a hidden large
5X display/Wi-Fi/charging patchset.

Its [configuration][kernel-config] builds the serial console and pstore core,
but has:

```text
# CONFIG_PSTORE_RAM is not set
# CONFIG_PSTORE_CONSOLE is not set
CONFIG_USB_F_ACM=m
CONFIG_USB_CONFIGFS=m
```

Those details matter for a minimal initramfs: a ramoops DT reservation alone
cannot produce logs with the RAM backend disabled; modular gadget support
needs the modules included/loaded plus working USB hardware and setup.
Updating the version number does not create missing DT/driver integration.

The device wiki mixes historical downstream information, headline feature
badges and older mainline notes. Treat "screen works" or "battery works" without
an identified kernel/image as ambiguous. This page prioritizes the checked
package/code and explicit local observations.

## Hardware and support matrix

The vendor references below use the pinned Android-derived kernel commit
`65a266ae3d341b04bcf70250c7fa1f28cf687425` (Lineage 15.1 branch snapshot,
December 2018). That is a useful source reference, not a claim that its build
is byte-identical to Google's installed kernel.

| Component | Identification and vendor evidence | Mainline status / realistic work |
| --- | --- | --- |
| **CPU / SoC** | MSM8992, four A53 plus two A57; all six online live | Basic boot foundations exist. Resolve firmware-compatible secondary-core startup; separately validate frequency scaling, idle, watchdogs and thermals. |
| **RAM / reservations** | 2 GB nominal; stock memory total captured; shared firmware/modem/splash carveouts | Board DT has reservations and historical overlap fixes. Correct handoff and carveouts remain essential; do not make all physical RAM available. |
| **eMMC** | Family uses eMMC 5.0; exact unit part/capacity unqueried. A teardown identifies a Toshiba 16 GB part in its sample, not automatically this unit. | Upstream SDHCI and enabled `sdhc1`/HS400 board settings exist. A strong early read-only milestone; writes and reliability still require validation. |
| **USB data controller** | Vendor DWC3/PHY integration; stock ADB and normal bootloader USB observed | Shared upstream DWC3 node exists. PHY, supplies, role detection and sustained gadget operation must be checked on the actual test kernel. No assumption of working USB serial/network. |
| **USB-C connector / CC** | Vendor **FUSB301**, I2C 5:0021; same address enumerated live. Public manufacturer datasheet exists. | Exact upstream FUSB301 driver was not verified. CC role/current detection is separate from the DWC3 core; nearby FUSB302/303 names are not substitutes. |
| **USB OTG / power output** | Physical USB-C, vendor role/charger controls | Needs working host role, VBUS control, current limits and no backfeed. Host operation and simultaneous charging are different questions. Do not copy ambiguous wiki OTG badges. |
| **Main PMICs** | Qualcomm **PM8994 / PMI8994**, vendor DT and teardown | RPM/SPMI regulator infrastructure exists. Correct rails do not imply a functioning charger, fuel gauge or complete low-power implementation. |
| **Primary charger** | Live supply driver **`qpnp-smbcharger`**; vendor **PMI8994 charger** with board-specific temperature/current/battery policy | No complete upstream charging path verified for this board. Upstream `qcom_smbx` lists PMI8998/PM660, not proof of PMI8994 support. Safety-critical integration, not a few voltage properties. |
| **Parallel charger** | Live `usb-parallel` uses **`smb135x-charger`**; vendor DT explicitly declares **SMB1358**, I2C 6:001c, also enumerated live | Must coordinate with primary charger and source limits. Similar SMB charger drivers do not establish register compatibility or policy. |
| **Fuel gauge / battery** | Live BMS driver **`qcom,qpnp-fg`**; BL-T19-family 2,700 mAh pack; status/voltage/temp/counter available through Android service | Need gauge/profile, temperature, termination, low-battery shutdown and calibrated reporting. No safe unattended native-Linux charging or battery-only endurance demonstrated. |
| **Display controller** | Qualcomm MDSS/MDP5-era DSI pipeline in vendor kernel | DRM/MSM concepts exist, but checked board/shared DT lacks the complete display path. Requires controller/PHY/clocks/IOMMU and transfer integration, not just a panel node. |
| **LCD / panel** | Vendor preferred **JDI JD35695B, 1080x1920, RGB888, 60 Hz, DSI command mode**; selected source includes reset/TE and initialization tables | Much better identified than EVO's panel. An external generated driver exists, but no working mainline phone display was established. Changing pixels, TE refresh and cold power-on must work, not only a retained splash. |
| **Panel bias / backlight** | Vendor **DW8768**, I2C 5:003e, external display bias; same address enumerated live. PMI8994 WLED settings. | Upstream WLED building blocks exist; no exact DW8768 upstream driver verified. Do not assign a similar TI regulator by function alone. Enabling backlight is not evidence that DSI scanout works. |
| **Touch** | Vendor **Synaptics RMI4**, I2C 2:0020, reset/IRQ, supplies and firmware filename; address enumerated live. Exact silicon/product ID unqueried. | Upstream RMI4 I2C and F11/F12 support are promising. Translate vendor `synaptics,rmi4` to applicable `syna,rmi4-i2c` binding; validate functions, firmware, coordinates and wake behavior. "No upstream touchscreen driver" is too broad. |
| **GPU** | Live **Adreno 418**, stock Qualcomm GLES 3.2 renderer | Shared A4xx code exists, but checked Linux/Mesa device catalogs name **405/420/430, not 418**. Actual chip-ID mapping and exact enablement remain unverified, in addition to DT, clocks, IOMMU/OCMEM, firmware and power. Do not promise acceleration. |
| **Wi-Fi** | **QCA6174**, vendor/teardown; live PCIe endpoint enumerates, but vendor/device files were not readable | Upstream ath10k PCI support exists. Missing platform PCIe/power/reset integration and compatible firmware/board data matter; SDIO Wi-Fi instructions for other phones do not apply. |
| **Bluetooth** | Vendor QCA6174-family path, UART and supplies/reset; controller revision not obtained | Upstream HCI/UART/QCA infrastructure may be reusable; exact revision, patch loading, wake handshakes and audio need verification. Wi-Fi identification does not settle BT revision. |
| **Audio** | **WCD9330/Tomtom**, SLIMbus, Q6/ADSP, board routing and speaker supplies | Significant platform/DSP/codec/machine-driver work. WCD9335 upstream code is not an exact WCD9330 match. ALSA availability alone is not working speaker/microphone support. |
| **Sensor hub** | Vendor SPI `nanohub`; `spi7.0` enumerated; teardown identifies **STM32F411CE** | Protocol/firmware integration is distinct from individual sensor drivers. AOSP publishes context-hub firmware code, but this exact board's source/binary/rebuild match is not established. Do not assume every hub firmware is an opaque blob. |
| **Accel / gyro** | Live Android service names **Bosch BMI160** | Upstream BMI160 IIO driver exists; sensors behind the hub cannot necessarily be bound directly on the application CPU's I2C bus. No fresh motion test performed. |
| **Compass** | Live Android service names **Bosch BMM150** | Upstream support through `bmc150_magn`; hub/protocol and calibration integration remain. Do not assign AKM from another Nexus model. |
| **Pressure / temperature** | Live **Bosch BMP280** service | Upstream driver exists; hub routing, timestamps and interpretation still need work. |
| **Light / proximity** | Live **Rohm RPR0521** services | Upstream chip driver exists; topology, interrupts and wake policy still need validation. |
| **Rear camera / autofocus** | Vendor **Sony IMX377**, actuator/EEPROM and **ST VL6180** laser-ranging path; no capture test | Sensor controls, CSI/ISP, firmware, autofocus and userspace are separate dependencies. Defer for UI/voice goals; exact module documentation incomplete. |
| **Front camera** | Vendor **OmniVision OV5693**, EEPROM/power sequence; no capture test | Upstream OV5693 sensor driver exists, but no complete MSM8992 camera pipeline integration demonstrated. A sensor driver alone does not provide pictures. |
| **Cellular / GNSS** | MSM8992 modem subsystem, radio firmware and GNSS vendor stack; teardown **WTR3925 is the RF transceiver**, not the modem processor | Remoteproc/shared-memory/RPC, firmware and userspace integration unresolved. Do not treat the wiki's WTR3925 "modem" label as a full hardware description. Defer. |
| **NFC** | Vendor **NXP PN548**, I2C 9:0028; address enumerated live | Protocol, firmware and exact upstream-compatible path need verification; PN54x family names are not proof of a board match. |
| **Fingerprint** | Vendor FPC1020-family compatible plus **`fpc,use_fpc2050`** flag | Exact part/interface unresolved; stock secure-world/userland path is not a generic desktop fingerprint stack. No upstream bullhead integration established. Defer rather than claim impossible. |
| **Keys / LEDs / haptics** | Vendor GPIO/PMIC keys, RGB notification LED and PMI8994 LRA haptics | Standard frameworks exist; translate wiring and limits. Registered alternatives are not physical-chip tests. |
| **Thermal / suspend** | Vendor temperature, current-limit, CPU and charging policies; short Android battery snapshots | Need TSENS/thermal trips, CPU/regulator policy, wake sources and measured suspend drain. Booting once or seeing a plausible temperature is not safe unattended operation. |

## Documentation: what exists, and what is missing

| Area | Available evidence | What it does not establish |
| --- | --- | --- |
| Board / SoC | Pinned [upstream board][board-mainline] and [SoC DT][soc8994]; extensive [vendor board includes][board-vendor]; [teardown][teardown] | A complete current Qualcomm programming manual or board schematic. Teardown part markings are for that sample, not a live identification of every fitted component here. |
| Display | [JD35695B commands/timings][panel-vendor], [power/reset/TE wiring][display-vendor], external [panel-driver reference][panel-gist] | A verified exact module datasheet, working controller pipeline or tested external patch. No panel register experiment was performed. |
| Touch | [Vendor RMI4 wiring/config][touch-vendor], [upstream I2C transport][rmi4] and function drivers | Exact controller ID/build and configuration compatibility. Firmware filename is not a firmware dump or version query. |
| USB-C | [FUSB301 manufacturer datasheet][fusb301], [vendor integration][misc-vendor] | A working modern role-switch/charger implementation. Type-C detection is not USB-PD high-voltage negotiation. |
| Display bias | [Vendor DW8768 binding and sequencing][regulators-vendor], matching live I2C address | Exact public full DW8768 manual and modern driver not verified. Similar-looking regulator part names are not substitutes. |
| Sensor hub | [STM32F411CE manufacturer documentation][stm32], [SPI/GPIO vendor binding][hub-vendor], [AOSP firmware tree][nanohub] | Exact bullhead firmware build, host protocol compatibility and complete upstream sensor exposure |
| Charger / PMIC / codec | Vendor source/DT, current driver names, upstream related drivers | Public full register manuals and safe equivalent implementations for PMI8994/SMB1358/WCD9330. No claim these are intrinsically undocumented or impossible, only not verified here. |
| Wi-Fi / GPU / remote processors | Upstream driver families, [Linux A4xx chip catalog][a4xx-catalog], [Mesa device list][mesa-devices], Google [vendor-binary catalog][google-drivers] | Exact A418 support/chip-ID mapping, blob redistribution permission, matching firmware ABIs or elimination of all proprietary dependencies |

The linked component PDFs are documentation leads, **not an assertion that a
Nexus-specific datasheet collection has been downloaded**. Public availability,
exact revision matching and reuse permissions should be checked when preserving
them. No manufacturer PDF is rehosted on this site.

### Binary dependencies and things not to overwrite casually

- **Wi-Fi/BT:** compatible device firmware, board data/NVRAM and patch files.
  Do not replace unique RF calibration or publish per-unit addresses.
- **GPU/video:** command-processor/video firmware is separate from Mesa and
  Android EGL/OMX libraries. A working vendor GLES renderer does not prove a
  mainline loader can consume the same files unchanged.
- **Modem/audio DSP/GNSS:** matching remote-processor firmware and configuration;
  not all assets are in the system partition.
- **Android HALs/libraries:** built for Android/Bionic and vendor interfaces,
  not drop-in glibc Linux drivers. Halium/libhybris-style reuse is a different
  stack from upstream kernel support.
- **Touch/sensor hub/fingerprint:** firmware and/or specialized protocol and
  trusted-environment dependencies may matter. Do not reflash embedded
  controllers merely to identify them.

The original signed final Google full OTA was retained privately, with its
official SHA-256 verified. **The phone reached final firmware through the
owner's normal Google updates; that archived ZIP was not manually sideloaded.**

## Origins and activity: not a finished RHEL phone

[Initial upstream MSM8992/bullhead support][initial-dt] was submitted by
**Jeremy McNicoll in November 2016**, using a Red Hat address, and entered Linux
4.10 through Qualcomm/ARM maintenance. The board file carried LG and Linux
Foundation copyrights; it initially added only 41 board-specific lines plus
SoC/pinctrl descriptions.

His [2017 conference presentation][jeremy-slides] reported one CPU, initramfs,
serial, clocks, pinctrl and storage bring-up, with other subsystems remaining
work. This is evidence of upstream enablement, **not a supported RHEL/Fedora
phone product**. Later contributors added storage, memory, regulators and
revision fixes; [2023 regulator work][regulator-history] explicitly used
downstream settings.

The package had a [July 2026 LLVM-build change][llvm-change] and
[September revision selection][revision-change]. These show some maintenance,
not a recent display/Wi-Fi/charging breakthrough or a commitment to finish.
The current project wiki/package links redirect from postmarketOS URLs to
Nura-hosted infrastructure; follow the actual code and dated claims rather
than assuming a project's branding or category implies support.

## Minimal Linux boot and observation

No mainline image has been built or booted in this investigation. The desired
first result is **a verifiable initramfs boot**, not a desktop installation.

1. Resolve the revision/DT and bootloader handoff; preserve memory reservations.
2. Package an ARM64 kernel, the intended DTB and a tiny initramfs in an
   Android-format boot image. Initially avoid mounting/writing Android storage.
3. Establish an observation path before experimenting. USB enumeration alone,
   a bootloader logo or a black screen is insufficient evidence.
4. Only with separate owner authorization for unlocking, attempt a temporary
   RAM boot if the bootloader supports it. USB debugging authorization and
   discardable data do not themselves authorize unlocking.
5. Recover logs, return to working Android, and assess one hardware milestone
   at a time. Do not replace recovery or flash a root filesystem as a first step.

### What we actually checked about logs

- A stock bootloader round trip succeeded; `version-hardware` reported
  `rev_1.0`, and the phone returned to normal Android.
- Pstore/debugfs were mounted, but stock Android blocked direct ADB-shell
  reads. A compiled filesystem and a mounted directory are not readable logs.
- Android's `dumpsys dropbox --print SYSTEM_LAST_KMSG` returned **two existing
  kernel-log records without root**. That is a useful stock post-mortem reader.
- **Not proved:** that a custom kernel writes compatible records, that they
  survive the return boot, or that Android imports them. Their presence does
  not establish a cross-kernel observation pipeline.
- The packaged kernel's RAM/console pstore options are disabled. They would
  need suitable configuration and matching reserved-memory layout before relying
  on this method; no panic was induced to test it.
- The phone has a vendor earjack-debugger path and a documented
  [Nexus serial-cable design][debugcable]. A suitable electrically compatible
  cable is separate hardware, **not an ordinary headphone cable or evidence
  that any connected USB-UART adapter is wired to the phone**. Electrical design
  and voltage compatibility require review before connecting.

Root or a temporary recovery might later aid specific diagnostics, but neither
creates missing mainline USB/display drivers or automatically fixes pstore.
All ADB helpers used for this report were stopped; no persistent device service
or root installation was left behind.

## Feasibility: supportable, hard, and outside scope

| Goal | Assessment today |
| --- | --- |
| Preserve a working stock baseline and inspect hardware | **Achieved.** Final firmware, locked/green boot and scoped inventory confirmed; raw records/OTA privately preserved. |
| Android thin client / networked UI | **Most practical near-term route.** Existing Android hardware stack avoids porting display/audio/charging. Exact app and server interoperability still needs testing on this Nexus. |
| Newer Android / Linux userspace under Android | **Plausible separate project.** Unofficial Lineage exists; a chroot retains its vendor kernel and does not provide a mainline Linux upgrade. |
| Minimal native Linux kernel/initramfs experiment | **Worth a bounded investigation.** Upstream DT/storage/serial foundation exists, but DT selection and observation remain real gates. |
| Mainline 2D UI + touch | **Supportable in principle, substantial integration.** Panel commands and a touch-driver family exist; display controller/PHY/refresh, regulators and input configuration still need proven operation. |
| Mainline networked touch appliance | **Not demonstrated.** Needs the above plus reliable USB networking or PCIe Wi-Fi, safe charging, thermal control and suspend/runtime-power validation. |
| Voice satellite | **Do not assume audio is easy.** WCD9330/Q6/machine routing is a major independent dependency. Android/server-side processing or, eventually, verified USB audio may be more realistic. |
| Complete modern Linux smartphone | **Poor first target.** Cameras, telephony/GNSS, fingerprint and multimedia add large dependencies not needed for a terminal. |

### Things not solved by software updates

- **USB-C does not mean USB 3.0:** this phone's vendor configuration limits
  the data port to USB 2.0/high speed.
- There is no microSD slot or additional physical RAM to enable in a DTS.
- Mesa documents **no Turnip Vulkan support for A5xx or earlier**. Do not
  promise hardware Vulkan on Adreno 418; software rendering is a separate issue.
- A newer Android security date does not update every old closed firmware
  component or meet modern GrapheneOS device requirements.
- A new DT/kernel does not repair worn eMMC, a deteriorated battery, broken
  connector or the family's known boot-loop hardware failures. Six online cores
  in one Android snapshot neither diagnoses a fault nor guarantees future health.

**No core UI/networking component is declared fundamentally impossible merely
because a driver is missing.** The current blockers are implementation,
firmware/documentation, validation and maintenance cost. Conversely, do not call
them supported just because source or a similar chip's driver exists.

## Reassessment checklist

| Requirement | Evidence needed before claiming success |
| --- | --- |
| Revision / boot | Exact tested DT/image and repeatable boot on this LGH790; reconcile property/board-ID discrepancy |
| Observation | Actual custom-kernel logs reaching host serial or surviving into the stock reader; not merely pstore enabled |
| CPU / storage | Known usable cores, stable memory map, read-only eMMC tests before writes, justified thermal/power configuration |
| USB | Repeated gadget transfers; separately test host role, peripheral power and charge/host interactions |
| Display | Cold init, moving pixels, refresh/TE, brightness and screen-off/on; retained firmware splash does not count |
| Touch | Actual input coordinates, orientation, release/multitouch and suspend/wake |
| Networking | Wi-Fi association plus sustained traffic/reconnect; firmware/power/PCIe reliability, not only driver probe |
| Battery / thermals | Valid measurement units, source limits, pack-specific policy, charge termination/fault/disconnect and low-battery behavior |
| Runtime power | Measured idle/load/suspend and wake reliability before unattended operation |
| Optional audio | Real recorded speech and audible playback through intended routes; protocol/sample-buffer activity alone is insufficient |
| Maintenance | Exact merged versus out-of-tree patches, current package/config, source revisions and known regressions |

Review again after a concrete shared MSM8992/MSM8994 milestone rather than
assuming a newer kernel release or a year of elapsed time solves board support.
The separate EVO 3D and TouchPad investigations are useful comparisons, not
compatibility proofs for this hardware.

## Source map and private evidence boundary

The owner archive contains the firmware/provenance, hardware inventory,
selected earlier revision/update/log-export records and the public source
snapshots used here. Raw logs, unique serials/MACs, calibration, account data,
biometrics and firmware binaries are **not published**.

Key starting points:

- [Linux board DT][board-mainline], [revision 1.0][rev10],
  [revision 1.01][rev101], [MSM8992][soc8992], [shared MSM8994][soc8994].
- [Vendor board][board-vendor], [display][display-vendor],
  [panel commands][panel-vendor], [touch][touch-vendor],
  [USB-C/fingerprint][misc-vendor], [power policy][power-vendor],
  [wireless/NFC][connectivity-vendor], [sensor hub][hub-vendor],
  [camera][camera-vendor] and [audio routing][audio-vendor].
- [Experimental package][kernel-package], [configuration][kernel-config],
  [device wiki][device-wiki], [SoC wiki][soc-wiki].
- Existing upstream building blocks: [A4xx GPU][a4xx], [ath10k PCI][ath10k],
  [OV5693 sensor][ov5693], [BMI160][bmi160], [BMM150-family driver][bmm150],
  [BMP280][bmp280], [RPR0521][rpr0521], [PMI8994 WLED][wled].
  The checked [Qualcomm charger driver][smbx] names other PMICs, not an
  established PMI8994 charger match.
- [Google OTA catalog][google-ota], [vendor binary catalog][google-drivers],
  [unofficial Lineage release][lineage-release] and
  [its installation prerequisites][lineage-install].

[board-mainline]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm64/boot/dts/qcom/msm8992-lg-bullhead.dtsi
[rev10]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm64/boot/dts/qcom/msm8992-lg-bullhead-rev-10.dts
[rev101]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm64/boot/dts/qcom/msm8992-lg-bullhead-rev-101.dts
[soc8992]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm64/boot/dts/qcom/msm8992.dtsi
[soc8994]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm64/boot/dts/qcom/msm8994.dtsi
[board-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead.dtsi
[display-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-panel.dtsi
[panel-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/dsi-panel-jd35695b-1080p-cmd.dtsi
[touch-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-touch.dtsi
[misc-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-misc.dtsi
[power-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-pm.dtsi
[connectivity-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-connectivity.dtsi
[hub-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-sensorhub.dtsi
[camera-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-camera.dtsi
[audio-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-sound.dtsi
[regulators-vendor]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/arch/arm64/boot/dts/lge/msm8992-bullhead-regulator.dtsi
[device-wiki]: https://wiki.nura.eco/wiki/Google_Nexus_5X_(lg-bullhead)
[soc-wiki]: https://wiki.nura.eco/wiki/Qualcomm_Snapdragon_808/810_(MSM8992/MSM8994)
[kernel-package]: https://gitlab.nura.eco/nura/pmaports/-/blob/f3eb5b5e4ee38f0b870654f8536e96b3fc61b8e9/device/testing/linux-postmarketos-qcom-msm8994/APKBUILD
[kernel-config]: https://gitlab.nura.eco/nura/pmaports/-/blob/f3eb5b5e4ee38f0b870654f8536e96b3fc61b8e9/device/testing/linux-postmarketos-qcom-msm8994/config-postmarketos-qcom-msm8994.aarch64
[revision-change]: https://gitlab.nura.eco/nura/pmaports/-/commit/a706faf50f7d556631a01c8817ace051c2bfd635
[llvm-change]: https://gitlab.nura.eco/nura/pmaports/-/commit/f3eb5b5e4ee38f0b870654f8536e96b3fc61b8e9
[initial-dt]: https://github.com/torvalds/linux/commit/6a6d1978f9c0d818b4370903e1f3eecf1681c932
[regulator-history]: https://github.com/torvalds/linux/commit/2866527093ddbc6356bb31f560f0b4b4decf3e2e
[jeremy-slides]: https://events.static.linuxfound.org/sites/events/files/slides/JRM_NEXUS_ELC_2017.pdf
[teardown]: https://www.ifixit.com/Teardown/Nexus+5X+Teardown/51318
[rmi4]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/input/rmi4/rmi_i2c.c
[panel-gist]: https://gist.github.com/jbg/6d9818b24f30c3149e569f0821f5cf9d/a251d5e6fa2bfa7c49c9d107f7b85c9f9958e25c
[fusb301]: https://www.onsemi.com/pdf/datasheet/fusb301-d.pdf
[stm32]: https://www.st.com/resource/en/datasheet/stm32f411ce.pdf
[nanohub]: https://android.googlesource.com/device/google/contexthub/+/refs/heads/main/firmware/
[debugcable]: https://android.googlesource.com/device/google/debugcable/
[google-ota]: https://developers.google.com/android/ota#bullhead
[google-drivers]: https://developers.google.com/android/drivers#bullhead
[lineage-official]: https://wiki.lineageos.org/devices/bullhead/
[lineage-release]: https://github.com/rthery/android_builds/releases/tag/22.2-20261117-UNOFFICIAL-bullhead
[lineage-install]: https://github.com/rthery/android_builds/blob/main/devices/bullhead/lineage-22.2/INSTALL.md
[graphene]: https://grapheneos.org/faq#supported-devices
[a4xx]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/gpu/drm/msm/adreno/a4xx_gpu.c
[a4xx-catalog]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/gpu/drm/msm/adreno/a4xx_catalog.c
[mesa-devices]: https://gitlab.freedesktop.org/mesa/mesa/-/blob/main/src/freedreno/common/freedreno_devices.py
[ath10k]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/net/wireless/ath/ath10k/pci.c
[ov5693]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/media/i2c/ov5693.c
[bmi160]: https://github.com/torvalds/linux/tree/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/iio/imu/bmi160
[bmm150]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/iio/magnetometer/bmc150_magn.c
[bmp280]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/iio/pressure/bmp280-core.c
[rpr0521]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/iio/light/rpr0521.c
[wled]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/video/backlight/qcom-wled.c
[smbx]: https://github.com/torvalds/linux/blob/87b69755cfd30f028f8f8822a7f1ea88036f7d88/drivers/power/supply/qcom_smbx.c
