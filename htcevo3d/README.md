# HTC EVO 3D: recovery and Linux prospects

**Last assessed: December 28, 2026. Next suggested review: late 2027, or after
substantial MSM8x60 support lands.**

This is a research handoff for a recovered **GSM HTC EVO 3D**, not the CDMA
model. Stock Android now boots. Modern Linux has not been booted on this unit.
The current decision is to preserve the working phone and defer a modern
kernel port until more shared infrastructure is demonstrably reliable.

## Desired result

The useful target is not a replacement everyday smartphone. It is a small,
powered, network-connected appliance with:

- A reliable 540x960, LVGL-like 2D UI and touch input.
- Wi-Fi or USB networking.
- Safe battery monitoring, charging and shutdown; no boot/charging loop.
- Optionally USB host/OTG for peripherals.
- Possibly microphone/speaker support for a server-backed voice satellite,
  with wake-word detection either locally or on a server.

GPU acceleration, cellular, cameras, stereoscopic 3D and hardware video decoding
are optional and should not block an initial useful device.

**Do not assume it can run indefinitely without a battery from USB power.**
That capability has not been established. OTG host power and simultaneous
charging are separate board-level questions.

[TOC]

## Identity and recovered baseline

| Item | Confirmed baseline |
| --- | --- |
| Product | HTC EVO 3D GSM, board `shooter_u` / Android name `shooteru` |
| Model / carrier IDs | `PG8631000` / `ROGER001`; physical model label PG86310 |
| SoC | Qualcomm MSM8260, Snapdragon S3 / MSM8x60 family |
| CPU / GPU | Two nominally 1.2 GHz Scorpion ARMv7 cores; Adreno 220 |
| RAM | Nominally 1 GB; captured stock kernel exposes about 816 MB after platform reservations |
| Storage | Hynix eMMC exposing 2.25 GiB and 32 partitions; external microSD slot |
| Working stock firmware | Original signed Rogers RUU 3.28.631.1 |
| Android / kernel | Android 4.0.3, HTC Sense 3.6; Linux 3.0.16-ge733189 |
| HBOOT | 1.53.0007; subsequently UNLOCKED using the original HTC-issued token |
| Security state | S-ON retained. UNLOCKED is not S-OFF and does not automatically install Android `su`. |
| Demonstrated access | Fastboot, stock recovery, stock Android setup, stock Android ADB, and official GSM TWRP temporarily booted from RAM |
| Mainline status | No EVO 3D board DTS or working modern-kernel image was demonstrated in this investigation |

These are generic model/carrier identifiers, not a unique phone serial or IMEI.
The X515a retail identification is plausible, but firmware decisions should use
the actual model and carrier IDs.

## Recovery investigation: what happened

The phone initially presented only as **Qualcomm `05c6:9008` / QHSUSB_DLOAD**,
with no usable screen or normal boot. Batteryless USB connections briefly
exposed **9006 MMC storage**, allowing read-only partition backups.

1. HBOOT was identified as **1.53.0007**. The preserved historical HTC
   Unbricking Project GSM package contains **1.49.0007**, so its supplied
   bootloader was not a safe same-version replacement.
2. The exact Rogers RUU was found, downloaded and checked against its published
   MD5; ZIP member CRCs also passed. HBOOT differed from the stock payload by
   scattered, mostly single-bit changes. Repeat reads were not fully stable.
3. Full HBOOT writes over emergency storage failed. Small stock-data region
   writes made progress; the first was verified after reconnect, while the
   second initially lacked readback. Bootloader access eventually returned.
   This was a recovery experiment, not a generally safe unbrick recipe.
4. Stock recovery was flashed successfully. It booted, factory reset was
   possible, and off-mode charging became usable. Later kernel logs provided
   direct evidence of charging enabled and battery voltage rising.
5. An initial fastboot system flash used sparse transfers. **This old HBOOT
   accepted them but stored sparse-container bytes instead of expanding a
   filesystem.** "OKAY" was insufficient: the system could not mount. The error
   was corrected by writing the original raw image from temporary recovery,
   checking its complete readback hash and mounting it read-only.
6. Android still restarted. A battery-only attempt was caught in HBOOT without
   pulling the battery; a single temporary recovery boot preserved
   `/proc/last_kmsg`. The log confirmed `androidboot.mode=normal`, successful
   system/data/cache mounts, repeated Q6/modem startup failures and a kernel
   panic in the audio APR transport path.
7. File-level FAT comparisons found differences in **10 radio files and
   3 ADSP files**, predominantly single-bit changes. A direct recovery ADSP
   write appeared to finish but did not change readback. MMC status contained
   **R1_WP_VIOLATION**, consistent with S-ON protection. Radio was not blindly
   written after that failure.
8. The original signed RUU failed with generic error 99 while UNLOCKED.
   After an explicitly authorized relock, the same unmodified RUU passed
   signature/model/CID/version checks and reported completed radio, ADSP,
   system, boot, recovery and other firmware writes. **Android reached setup.**
9. The original saved HTC unlock token was subsequently accepted. The owner
   confirmed **UNLOCKED** on HBOOT again; S-ON was not deliberately changed.

### Conclusions, not overclaims

- Firmware content corruption is supported by file comparisons and successful
  recovery after rewriting. **Retention decay, wear, or another physical cause
  was not conclusively diagnosed.**
- A successful command, a driver probe, a USB "Charge Mode" label, or a charging
  LED alone is not adequate functional verification.
- Rewriting data does not repair worn-out storage. Recurring mismatches or
  read/write errors would warrant re-evaluating the hardware.
- Ordinary firmware update paths should be preferred over raw protected-region
  writes. Do not copy the emergency recovery experiments casually.
- Keep unique calibration/identity data separate from generic firmware.

## Hardware and modern Linux support

**Evidence categories:** "live" means queried from this actual restored phone;
"vendor" means an HTC-derived driver/board reference; "upstream" means relevant
code exists, not that it has been tested on this board. A registered I2C device
or reported sensor string is not a complete functional hardware test.

| Hardware | Identification / evidence | Modern Linux outlook and remaining work |
| --- | --- | --- |
| MSM8260 / Scorpion | CPU and board identity confirmed; same MSM8x60 family as APQ8060/MSM8660 | Upstream SoC building blocks exist. Need EVO-specific memory reservations, DT/boot handoff and validation. SMP, DVFS and idle are distinct milestones. |
| PM8058 / PM8901 | Both identified in stock logs | Upstream PMIC/regulator infrastructure exists. Board consumers, constraints, reset and resource voting still need correct integration. |
| eMMC | Live Hynix manufacturer; 2.25 GiB; partition inventory backed up | Existing PL18x/MMCI and related MSM8x60 work are starting points. Test read-only before relying on writes or DMA. |
| microSD | Physical slot and vendor support | Controller, supplies, detect GPIO and pin configuration need confirmation. Do not assume a board DTS is sufficient for reliable storage. |
| USB | ChipIdea integrated 45 nm PHY identified in HTC board code | Same-family modern work exists. Need clocks, resets, supplies, PHY tuning, VBUS and reliable device-mode enumeration. Host/OTG adds role and output-power handling. |
| Charger | **TI TPS65200**, live I2C `4-006a` | Public datasheet and HTC driver exist; no verified modern upstream driver found. Needs safe charge limits, temperature/battery-type policy, source detection, termination, fault/timer and suspend integration. |
| Battery monitoring | HTC PM8058 ADC path plus userspace battery policy | Voltage/temperature/identity/calibration and low-battery shutdown require integration. Fastboot voltage readings were implausible; do not trust them as actual cell voltage. |
| Suspend / thermal | Vendor implementation and related platform work | Still a separate high-risk reliability milestone. Booting does not prove safe unattended charging, suspend or battery life. |
| Adreno 220 | Published hardware and working Android graphics stack | Mesa Freedreno supports the A2xx family. Need compatible GPU kernel interfaces, firmware, clocks and memory management. No Vulkan capability should be expected. |
| Display controller | **MDP4 + MIPI-DSI command mode**, confirmed in the actual boot log | Upstream MDP4/DSI is a foundation, not demonstrated support for this old command-mode path. CPU-rendered pixels still need active transfers to the panel. |
| LCD | **540x960 Sharp/Novatek**, `PANEL_ID_SHR_SHARP_NT` | Needs panel commands, power/reset timing, DSI PHY/controller integration, TE/refresh and backlight. Not interchangeable with the TouchPad's LVDS display. |
| Framebuffer handover | HBOOT can display its logo | `simplefb`/`simpledrm` only helps if firmware leaves genuine scanout from a known RAM buffer. A logo retained in panel memory is not evidence that Linux can refresh it. |
| Touch | **Atmel QT602240/maXTouch**, live `10-004a` | Upstream `atmel_mxt_ts` exists. Verify exact compatibility, configuration, IRQ/reset, supplies, orientation and calibration. |
| Wi-Fi | **Broadcom BCM4329**, live SDIO **`02d0:4329`**, three functions; stock module `bcm4329`, bus driver `bcmsdh_sdmmc` | Current upstream **brcmfmac explicitly supports BCM4329**. Remaining work includes SDIO/power/clock/IRQ, compatible device firmware and board-specific NVRAM. No mainline network test performed. |
| Wi-Fi controller | Live `mmc2/device` maps to **`msm_sdcc.4` / SDC4** | Linux host numbering is not a stable DT identifier. Translate the controller and board resources rather than hardcoding `mmc2`. |
| Bluetooth | Live rfkill name `bcm4329`; vendor UART/GPIO implementation and BCM4329 patch file | Exact running controller revision not obtained. Need UART transport, patch loading, shared clock, shutdown/reset and wake signals. Pairing/audio untested. |
| Audio | AIC3254 path on live `spi0.0`, TPA2051D3 amplifier at `4-0070`, Qualcomm Q6/DSP | Needs compatible machine routing, codec/amp support, DSP loading, clocks and configuration. ALSA framework presence does not provide complete playback/microphone support. |
| Modem / GNSS | Qualcomm remote processors, separate radio and ADSP firmware; legacy HTC RIL/RPC libraries | No demonstrated mainline telephony or GNSS path for this phone. Defer for the intended UI/voice appliance. |
| Accelerometer | BMA250 identified in vendor MPU stack | Upstream BMA250 support exists in `bma180.c`; auxiliary-bus access, orientation and IRQ require validation. |
| Gyro | MPU3050, live I2C `11-0068` | Upstream MPU3050 driver exists. Board integration and actual readings untested. |
| Compass | AK8975 identified in vendor MPU stack | Upstream `ak8975.c` exists. Verify access behind the MPU, supplies and orientation. |
| Light / proximity | ISL29029, live `11-0045`; corresponding input names | Exact upstream compatibility remains to be established. Similar sensor names are not enough. |
| Front camera | Live attribute reports **Samsung s5k6aafx 1M**; registered candidates at `1-002d` and `1-003c` | Not a count of physical cameras. Sensor, CSI/VFE and userspace integration needed; capture untested. |
| Main / stereo cameras | Live attribute reports **Lite-on qs_s5k4e1 5M**; I2C `1-0020`; stereo path `sp3d_spi` at `spi2.0` | Complete stereo module internals remain unresolved. Significant porting; not needed for the target use case. |
| MHL | SII9234 registered at live `4-0039` | External display operation untested; defer. |
| Buttons / LEDs / haptics | Physical keys and vibration observed; vendor GPIO definitions available | Standard frameworks exist, but exact wiring and controller behavior still need consolidation. |
| Stereoscopic 3D | HTC display barrier and stereo-camera controls | Defer. Ordinary 2D operation should be the first display target. |

No modern-kernel support row above means "proven on this EVO 3D."

## Wi-Fi: what is known precisely

The driver module and the device firmware are different:

```text
Linux host driver -> SDIO -> BCM4329 running device firmware
```

- The stock module declares **GPL v2**, with matching driver-family source
  publicly available. A compiled `.ko` is not automatically a proprietary blob.
- Stock device firmware is `/system/etc/firmware/fw_bcm4329.bin` (265,720 bytes);
  an AP/STA alternative is `fw_bcm4329_apsta.bin` (266,008 bytes).
- The module refers to **`/proc/calibration`** for NVRAM. The node exists, but
  its contents were deliberately not collected in the hardware inventory.
- HTC's board code supplies shutdown, out-of-band IRQ and a shared
  Wi-Fi/Bluetooth sleep-clock path. Its legacy labels include IRQ GPIO 46,
  shutdown GPIO 96 and PM8058 sleep-clock GPIO 38. These are source-reference
  numbers, not commands to apply to modern global GPIO numbering.
- Current brcmfmac contains BCM4329 firmware selection and the
  `brcm,bcm4329-fmac` DT binding.
- **Not established:** exact silicon revision, compatibility of the stock
  firmware with current brcmfmac, NVRAM adaptation, network throughput or
  suspend/wake reliability.

Preserve original NVRAM privately before a port needs it. It may contain a
unique MAC address and RF/board settings; do not use another phone's calibration
or publish unique data.

## Where binary dependencies are involved

Binary firmware runs inside a device/remote processor. Android userspace
libraries execute on the application CPU and depend on Android ABIs. Board
configuration/calibration is a third category. These are not interchangeable.

| Category | Examples in the stock design | Implication |
| --- | --- | --- |
| Wi-Fi firmware | `fw_bcm4329.bin`, `fw_bcm4329_apsta.bin` | Open host driver still needs compatible firmware and NVRAM. |
| Bluetooth patchram | `BCM4329B1_002.002.023.0589.0632.hcd` | Filename indicates intended controller family/revision, not a live revision query. |
| GPU microcode | `leia_pfp_470.fw`, `leia_pm4_470.fw` | Separate from Mesa and Android EGL/GLES; modern-loader compatibility untested. |
| Video engine | `vidc_1080p.fw` plus Android OMX components | Hardware decoding is independent of 3D rendering. |
| Modem / Q6 | `MODEM.MDT` / `.B*`, Q6 segments in the radio partition | Stock mounts radio at `/vendor/firmware/misc` and creates firmware links. Not all blobs are in `/system`. |
| Audio DSP | `Q6.MDT` / `.B*` in the ADSP partition | Stock mounts ADSP at `/vendor/firmware/adsp`. Modern remoteproc/RPC integration is a separate task. |
| Audio data | Rogers/default ACDB files, AIC3254 CSV tables, CodecDSPID configuration | Calibration and routing need understanding; copying tables does not create an ALSA machine driver. |
| Android GPU libraries | `libEGL_adreno200.so`, GLES libraries, `libgsl.so` | Android/vendor userspace implementation; not directly usable as ordinary desktop Mesa. The filename does not change the chip's identity from Adreno 220 to 200. |
| Camera, RIL, GPS, sensors | Vendor HALs and companion libraries | Android ABI/routing dependencies. Mainline drivers may replace portions rather than reuse these binaries. |
| Battery policy | `/system/bin/htcbatt` and HTC kernel interfaces | Charging/battery behavior is not entirely in the charger driver. |

Presence of an ELF file does not establish that its implementation is
closed-source. Source availability and redistribution licenses need checking
independently. Firmware and private recovery material are not hosted here.

## Additional live hardware checks

A second stock-Android ADB inventory on December 28, 2026 obtained the following
**without root or a chroot**. No framebuffer pixels, personal files or wireless
scan results were captured; no radio toggle, reboot or firmware write was used.

| Area | Observed result | Why it matters |
| --- | --- | --- |
| Framebuffer | Visible **540x960, 32 bpp**; actual stride **2176 bytes** = 544 pixels | A direct-rendering application must allow **16 bytes of padding per visible row**. DSI RGB888 describes the link, not the framebuffer's storage format. |
| Buffer layout | Virtual **544x2880**; running kernel has `CONFIG_FB_MSM_TRIPLE_BUFFER=y` | Three 960-row buffers. This is measured configuration, not an assumption based on the panel driver's default. |
| Pixel metadata | ADB framebuffer header gives 8-bit channels at R0/G8/B16/A24 and packed size 2,073,600 bytes | The header's packed image size is not the physical framebuffer stride. Only the header was read; no pixel-transfer acknowledgement was sent. |
| Touch firmware | `ATMEL_x0080_x0020`: family **0x80**, firmware byte **0x20 = 2.0** | Confirms the preserved mXT224 firmware-2.x document is a relevant family/version reference. Exact configuration objects remain to be validated. |
| Existing access | ADB shell is in `graphics`/`input`; fb0 allows graphics-group access | A bounded native framebuffer/input experiment may not need `su`. Drawing and input injection were not tested. |
| Graphics stack | Live SurfaceFlinger reports Qualcomm **Adreno 220**, using an ES-CM 1.1 context | Confirms the vendor renderer, not the maximum supported GLES version. This is not evidence against GLES 2.0. |
| Power metadata | Regulator names, configured voltages and states readable through sysfs | Root is not required for all power information. The snapshot was screen-off, not a suspend/charging-safety validation. |
| Running kernel | Actual `3.0.16-ge733189` configuration preserved | Includes MDP4/DSI, triple buffering, Atmel touch, BCM4329_248 and debugfs. Compiled alternatives are not proof those devices are fitted. |

The vendor `msm_fb_type` attribute reports `unknown panel`, but its
[reporting function](https://github.com/Coolexe/shooteru-ics-crc-3.0.16-e733189/blob/a64dea85699f46199387c4be58505a47a97cbb5d/drivers/video/msm_8x60/msm_fb.c#L342)
omits the MIPI command/video cases. That string is not a display failure.
The [matching DSI settings](https://github.com/Coolexe/shooteru-ics-crc-3.0.16-e733189/blob/a64dea85699f46199387c4be58505a47a97cbb5d/drivers/video/msm_8x60/mipi_novatek_cmd_qhd_pt.c#L26)
and [selected Sharp panel commands](https://github.com/Coolexe/shooteru-ics-crc-3.0.16-e733189/blob/a64dea85699f46199387c4be58505a47a97cbb5d/drivers/video/msm_8x60/mipi_novatek.c#L1638)
already provide a useful porting recipe, though first-boot handling relies on
bootloader-initialized state and must not be mistaken for a complete cold-start
specification.

Exact panel/controller commercial ID and wireless silicon revisions remain
unresolved. No Bluetooth HCI device was exposed, stock has no checked `wl` or
HCI utility, and expected debugfs entries were absent. Display-ID reads in the
vendor source are compile-time-gated. **Root might help a specific later
diagnostic, but a chroot cannot create missing drivers or debug hooks.**

These observations improve hardware specificity, not demonstrated modern-kernel
support. No framebuffer/LVGL application or new kernel was tested.

## Is a modern Linux port worthwhile?

### Assessment in December 2026

**For a useful appliance, defer. For a driver-development hobby, plausible.**
The evidence is sufficient to start; it is not sufficient to predict a stable
networked, charging touch device with a small amount of DT work.

The missing DT would be **reconstructed from legacy C board files**, not simply
exported from Android. Missing driver behavior, initialization sequences and
safety policy cannot be expressed away by adding properties.

Priority order:

1. Preserve the working stock image, recovery and bootloader access.
2. Boot a minimal kernel/initramfs from RAM with correct reservations and
   useful early/persistent logs. Do not write to eMMC initially.
3. Get reliable USB device-mode serial/network access.
4. Establish battery/thermal measurements and a safe bounded-test power plan.
5. Add display refresh, backlight and touch.
6. Add Wi-Fi, then validate sustained networking and power behavior.
7. Add safe charging and suspend before considering unattended operation.
8. Only then assess microphone/speaker operation, wake-word processing and OTG.

A degraded battery or unreliable eMMC could make the project poor value
regardless of upstream progress. Android 4.0.3 is also obsolete: use trusted,
isolated networks and avoid sensitive accounts.

### What a year might buy

The best dependency to watch is the HP TouchPad's **APQ8060/MSM8x60** work.
Progress could reduce the burden of USB, storage, clocks, interconnects,
CPU/GPU/DSP and power-domain bring-up. Upstream review may turn large
experimental branches into smaller, maintained driver dependencies.

That is a possibility, not a promised schedule. The EVO 3D's exact command-mode
panel, TPS65200/ADC integration, audio routing and board DTS still need a
device-specific owner. A tablet's LVDS display or different charger is not
proof that this phone's display/charging is solved.

### Reassessment checklist for a future agent

Start from this dated evidence, not an assumption that all "Scorpion" devices
share a working BSP. Produce a new go/no-go table before proposing flashes:

| Requirement | Evidence to seek next time | Acceptance target |
| --- | --- | --- |
| Shared SoC support | Actual merged commits/releases and maintained MSM8x60 branches/configs | Repeatable minimal boot; known required out-of-tree patches |
| USB device mode | CI/PHY/regulator/reset support on this generation | Repeated reliable enumeration and stable serial/network transfers |
| OTG, if needed | Host role, VBUS regulator/current limits and board wiring | Actual peripheral operation without unsafe backfeed or power assumptions |
| Display | MDP4 plus **DSI command mode**, correct PHY and Sharp/Novatek panel | Demonstrably changing pixels, backlight control and continued refresh; a static HBOOT logo does not count |
| Touch | Actual maXTouch chip compatibility and board configuration | Correct coordinates/orientation and sustained input |
| Wi-Fi | BCM4329 brcmfmac firmware/NVRAM compatibility and SDC4 integration | Association, traffic, reconnect and wake tests; driver probe alone does not count |
| Power | TPS65200 plus PM8058 ADC, battery ID, thermal and shutdown policy | Validated safe operation under load, disconnects, faults and relevant sleep states |
| Voice, optional | Microphone/playback routes and Q6 firmware support | Real recorded speech and audible playback; avoid treating nonzero samples as success |
| Hardware health | Repeat readback, battery condition and power stability | No recurring corruption or unexplained shutdowns |
| Software viability | Current ARMv7 userspace/kernel requirements and project activity | A maintained or intentionally bounded stack, not just an old demo |

Do not reset, relock, flash, root or change power-control registers merely to
perform a desk reassessment. Separate firmware/update authorization from
research. Hardware validation requires explicit owner involvement.

## Related projects: useful, with limits

- **[HP TouchPad MSM8x60 work][touchpad]**: closest SoC-family reference. The
  developer explicitly described Claude Code assistance in a
  [primary-source post][touchpad-statement]. Device-specific success is not
  equivalent to upstream support for all family members.
- **[HTC EVO Shift 4G / Speedy Linux 6.12][speedy]**:
  the [author's account][speedy-account] explicitly describes Claude-assisted
  bring-up and remaining shutdown/power-management problems. Different SoC.
- **[MSM8x60 status tracker][status]**: useful overview, not a vendor roadmap.
  Its pending claims were [added in May 2026][status-origin] based on the
  contributor's TouchPad kernel. Qualcomm-associated maintainers participated
  in tracking/review; no Qualcomm commitment to finish EVO 3D support was found.
- There were real 2026 submissions, including [interconnect support][icc] and
  [LPASS clock work][lpass]. A submission is not proof of merge.
- The TouchPad [linux-next branch][touchpad-next] had a December 7, 2026 build
  cleanup commit; that establishes some recent attention, not a large hardware
  milestone. Recheck authorship, dates, tests and actual code on the next visit.

## Other useful routes today

- **Stock Android thin client:** compatible VNC/RDP or historical XServer XSDL;
  applications run on a server while Android manages hardware and charging.
- **Android voice client:** a small legacy-compatible recording/playback app
  with server-side recognition and optional server-side wake word. Contemporary
  Home Assistant Android applications do not necessarily support ICS.
- **Vendor-kernel Linux userspace/chroot:** plausible for selected software;
  root is not automatically provided by an unlocked bootloader. Android audio
  and power services remain important, and the 3.0 kernel limits userspace.
- **Vendor-kernel framebuffer/Xorg:** recovery proves that display/input can
  work without Android's normal framework. Xorg acceleration is not established.
  A historical KGSL-DRM shim exists, but exact Mesa/libdrm compatibility needs
  investigation.

Modern Home Assistant server deployment is not the target: official 32-bit
architecture support ended in 2025. Lightweight clients/satellites are a
different question. CPU architecture cannot be upgraded to ARM64 by software,
and Adreno 220 will not acquire modern Vulkan support.

## Tested VNC client on stock Rogers ICS

On December 28, 2026, **bVNC Free v5.0.5** (versionCode `115054`,
`com.iiordanov.freebVNC`) was installed from the developer's
[historical release](https://github.com/iiordanov/remote-desktop-clients/releases/tag/v5.0.5)
using the
[original APK](https://github.com/iiordanov/remote-desktop-clients/releases/download/v5.0.5/freebVNC-v5.0.5_4-final.apk).
The APK declares minSdk 14 and includes ARMv7 libraries. Its ZIP CRCs and
signature validity on API 15 were checked, and a readback of the installed
APK matched the archived original exactly.

The process remained alive and the owner confirmed it opens normally after
unlocking the phone. The first launch-wait command timed out while the screen
was asleep/keyguard present; that was not treated as proof of a crash.
No root, chroot or firmware changes were required, and the temporary ADB helper
was stopped. The APK and private install/provenance records are archived.

**No end-to-end VNC session has been tested.** No server address or credentials
were configured. Remote input, latency, reconnect, native protocol libraries and
server authentication still need testing. Use trusted/isolated networking and
appropriate authentication; do not expose VNC publicly or weaken server security
to accommodate an old client. This site does not rehost the APK.

## ROM and source preservation

The private owner archive retains firmware, the original unlock attachment,
pre-repair backups, checksums, investigation records and kernel-source history.
This public page deliberately excludes raw logs, unique identifiers,
calibration and token material.

| Material | Status at archive time |
| --- | --- |
| Original Rogers 3.28.631.1 signed RUU | Retained privately; ZIP CRCs and published MD5 checked; later successfully used for full restoration |
| Original HTC unlock attachment | Privately backed up; reaccepted by this phone; no token data or token hash published |
| HTC GPL source | HTCdev's exact release link found, but it now redirects to a generic homepage. Preserved the [original full import][gpl-import] at commit `a64dea85699f46199387c4be58505a47a97cbb5d` and full history from the [Coolexe source mirror][gpl-mirror]; not claimed byte-identical to the retired HTC ZIP |
| Community kernel used for research | [Vendor-derived EVO 3D kernel][kernel]; 3.0.101 branch is a reference, not the exact restored 3.0.16 binary |
| KingCobra3D-ICS 1.6 | **Binary not recovered.** Original AndroidFileHost URL returns 404, Goo.im no longer resolves, preservation-index search found no copy. Preserve the [XDA thread][kingcobra], original links and published MD5 `7f30135c99b974552de585df77eb3059`; do not claim installed or archived |
| Historical HTC Unbricking Project | [Original developer's archive][unbrick] retained; supplied GSM HBOOT 1.49 image is not the restored 1.53 version |

Original Rogers archive identifiers:

```text
RUU_SHOOTER_U_ICS_35_S_Rogers_WWE_3.28.631.1_Radio_11.77.3504.00U_11.25.3504.06_M_release_262715_signed.zip
Bytes:   466297035
MD5:     4fea393771229a7b4254d38399fa6910
SHA-256: b797c136cc6719255908094777cf9e123124bb80e3c0308c808561f979b181fa
```

The historical MD5 is an additional download-matching check, not an
authentication guarantee or a substitute for source provenance.

## Surviving alternate ROM archives

Checked December 28, 2026. **Two GSM `shooteru` ROMs (about 360 MB)** were
downloaded and retained privately for comparison. No ROM was installed or
booted, and the phone remains on the recovered Rogers firmware.

| ROM | Verified package details | Value / limits |
| --- | --- | --- |
| CM9 nightly, September 29, 2013 | Android **4.0.4**, `shooteru`, boot image, `su`, BusyBox and init.d; ZIP CRCs passed and MD5 matches [Internet Archive's collection metadata](https://archive.org/details/cyanogenmod-archive) | A lightweight AOSP/ICS comparison with Sense. Nightly, untested here; current HBOOT/S-ON compatibility not established. |
| Unofficial CM11, August 28, 2015 | Android **4.4.4**, `shooteru`, **3.0.101-MiRaGe-KK+** boot kernel, `su`, BusyBox and init.d; ZIP CRCs passed | Newer legacy Android/vendor-kernel reference. The [GSM community index](https://4pda.to/forum/index.php?showtopic=258892) specifies **HBOOT 1.49/S-OFF**, unlike this phone's 1.53/S-ON baseline. 3D is reported unsupported; no functional tests performed here. |

Both installers format the system partition and write a boot image; neither
should be installed merely to repeat this assessment. Root-tool file presence
is not a successful root/hardware test. CM11's local hashes have no recovered
independent developer checksum; CM9's archive-metadata match is not independent
authentication of its original release. Both use old HTC fingerprints that do
not reflect their declared Android versions. No GApps or flashing/security-state
tools were downloaded.

### MIUI and other missing candidates

The owner recalls running MIUI, but the exact release is unknown. A particularly
useful historical lead is the original publisher's
[MIUI 2.8.3 GSM release](https://xiaomi.eu/community/threads/miui-rom-2-8-3-release.17463/):
`miuiandroid_shooteru-2.8.3.zip`, published MD5
`259d8a24e58d8cbaec62c717c3e4d3ad`. Its original file host and a named mirror no
longer resolve, and an exact Wayback binary lookup found no successful copy.

An [official GSM MIUI v4 2.7.18 announcement](https://xdaforums.com/t/official-miui-v4-announced.1778155/)
preserves a Xiaomi CDN URL, but it returned HTTP 403 to the download clients.
A 3.2.22 rehost listing uses an HTTP download link. An HTTPS probe of that server
failed certificate/hostname validation; verification was not disabled. The
owner then followed the original HTTP link and observed a redirect to
`miui_X515M_3.2.22_6475341568_4.0.zip` on Xiaomi's CDN, which returned an Akamai
Access Denied page. This establishes where retrieval failed, not whether the
asset has been deleted. The original
[MIUI v5 3.5.24 post](https://xiaomi.eu/community/threads/3-5-24.20564/)
also points to the dead MIUI Android file host. **No verified MIUI binary was
recovered**, rather than assuming a surviving web listing is a working download.
An old SD card or personal download backup may be the best remaining lead.

### Related MiCode MIUI porting project

[MiCode/patchrom-x515m](https://github.com/MiCode/patchrom-x515m) is directly
related: its
[pinned ICS build properties](https://github.com/MiCode/patchrom-x515m/blob/be4db9a2b8d5c05dedbc31aad432cb381326da37/other/build.prop)
identify **GSM `shooteru`, Android 4.0.3 and HTC Asia WWE 3.28.707.1**.
That is the same hardware family, not the exact Rogers carrier image.

It preserves device-specific framework/app patches, overlays and stock
boot/system inputs. The
[matching ICS manifest](https://github.com/MiCode/patchrom/blob/766337559d442e4e87518e4071b32c5eea8da564/default.xml)
explicitly includes the x515m project and separate shared build, Android,
MIUI and tools repositories. Complete device-project and small manifest Git
mirrors were preserved privately; those larger dependencies were not
synchronized. This is **not a ready-to-flash MIUI ZIP, a fully open-source ROM,
kernel source or a Linux DTS**.

The device branch's January 2013 commit could have been reused for later weekly
releases; it does not identify the owner's old ROM or establish a reproducible
3.2.22 build without matching shared inputs. Do not mix it with the manifest
repository's modern default branch.

**Build-side-effect warning:** the
[device makefile](https://github.com/MiCode/patchrom-x515m/blob/be4db9a2b8d5c05dedbc31aad432cb381326da37/makefile)
has an after-build target that mounts the phone's SD card, removes
`/sdcard/update.zip`, and pushes the generated ZIP via ADB. Nothing was built,
executed or sent to the phone while preserving this project.

### Other unavailable candidates

[Cool ICS v18](https://xdaforums.com/t/rom-kernel-cool-sense-02-sep-cool-ics-v18-oc-linaro-tweaks-450-ram-ext4-alignment.1671369/)
has an unreachable original download site. A 2014 CM11 AndroidFileHost listing
retains its filename/MD5 but the public download API returned no mirrors; the
newer 2015 CM11 was recovered from the community-linked MEGA mirror instead.
KingCobra remains missing as described above.

All of these Android versions are obsolete. Download availability is not an
installation recommendation, current security support or proof that a ROM works
with this unit's bootloader, firmware and battery policy.

## Preserved public datasheets

Collected December 28, 2026: **14 PDFs, 783 pages (about 16 MB)**, preserved in
the owner's private archive with source URLs, revisions, sizes and SHA-256
hashes. Page counts include publisher covers and package addenda.
The links below point to public source hosts; this site does not rehost PDFs
or imply redistribution permission. Some legacy documents retain restrictive
markings.

| Component | Public document links | Scope / caution |
| --- | --- | --- |
| TPS65200 | [TI datasheet, 62 pages](https://www.ti.com/lit/ds/symlink/tps65200.pdf) | Charger register/operating documentation, not HTC's complete battery-safety policy. |
| AIC3254 audio codec | [TI datasheet, 54 pages](https://www.ti.com/lit/ds/symlink/tlv320aic3254.pdf); [application/register reference, 157 pages](https://www.ti.com/lit/pdf/slaa408) | Detailed programming reference for TLV320AIC3254; board routing and Q6 integration remain separate. |
| TPA2051D3 audio amplifier | [TI datasheet, 36 pages](https://www.ti.com/lit/ds/symlink/tpa2051d3.pdf) | Exact identified amplifier family. |
| BCM4329 Wi-Fi/Bluetooth | [Broadcom/Cypress via DigiKey, 149 pages](https://media.digikey.com/pdf/Data%20Sheets/Cypress%20PDFs/BCM4329_RevF_Sep19,2016.pdf) | Substantial preliminary hardware datasheet, not just a brief. Compatible firmware and per-board NVRAM are still needed. |
| QT602240 / mXT224 touch | [Original Atmel summary, 6 pages](https://media.digikey.com/pdf/Data%20Sheets/Atmel%20PDFs/AT42QT602240,mXT224.pdf); [Microchip firmware-2.x datasheet, 48 pages](https://ww1.microchip.com/downloads/en/DeviceDoc/mXT224_2v0_Datasheet_DX.pdf) | The summary connects the names. Live ADB now reports family 0x80, firmware 0x20 (2.0), matching the 2.x family/version; exact configuration/object compatibility still needs validation. |
| BMA250 accelerometer | [Bosch via DigiKey, 75 pages](https://media.digikey.com/pdf/Data%20Sheets/Bosch/BMA250_Rev1.15_5-31-12.pdf) | Rev. 1.15 for the original BMA250, not BMA250E. |
| MPU-3050 gyro | [Product specification, 47 pages](https://www.glynstore.com/content/docs/invensense/PS-MPU-3000A.pdf); [register reference, 23 pages](https://www.glynstore.com/content/docs/invensense/RM-MPU-3000A.pdf) | InvenSense documents publicly served by distributor GLYN; legacy restrictive markings remain. |
| AK8975 compass | [AK8975/AK8975C datasheet, 34 pages](https://www.makerguides.com/wp-content/uploads/2024/11/AK8975-datasheet.pdf) | Public mirror; historical AKM URL returned 404. Exact package suffix on the phone is unconfirmed. |
| ISL29029 light/proximity | [Renesas/Intersil datasheet, 16 pages](https://www.renesas.com/en/document/dst/isl29029-datasheet) | Exact identified part, not a similarly named substitute. |
| S5K6AAFX front-camera family | [Samsung technical datasheet via BDTIC, 74 pages](https://www.bdtic.com/DataSheet/SAMSUNG/S5K6AAFX13.pdf) | EVT3.2-R03 sensor/ISP-family reference. Not HTC module wiring, rear stereo documentation or a verified match for the phone's sensor firmware revision. Initial default curl requests returned 403; a normal browser-compatible request succeeded. |
| MSM8x60 / APQ8060 | [Qualcomm product brief, 2 pages](https://www.qualcomm.com/content/dam/qcomm-martech/dm-assets/documents/Snapdragon_8x60_Product_Brief_June_2011.pdf) | Family feature summary only, **not a register-level TRM or an EVO 3D board manual**. |

**Remaining gaps, distinguished:**

- **Known parts, missing verified manuals:** a full Qualcomm programming manual,
  PM8058/PM8901 datasheets and an exact SiI9234 datasheet. SiI9234 already has an
  [upstream DRM bridge driver](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/bridge/sii9234.c);
  missing a PDF is not the same as missing driver support or proven EVO support.
- **Unresolved exact identities and documentation:** the Sharp module/Novatek
  controller model and Hynix commercial part number. No matched display
  datasheet has been verified; it is not established that the right manual is
  publicly available once the part is identified.
- **Incomplete module documentation:** the front-camera sensor-family manual
  is now preserved, but exact HTC module wiring/firmware and rear stereo-module
  and bridge documents remain unresolved.

### Display documentation: useful leads, not identifications

There are separate documents to seek: a **Sharp module specification**
(connector, power and physical/optical behavior) and a **Novatek controller
manual** (commands, registers and memory behavior). We do not yet have a
verified commercial part number and matched manual for either.

The [upstream NT35560 driver](https://github.com/torvalds/linux/blob/master/drivers/gpu/drm/panel/panel-novatek-nt35560.c)
uses extended PWM unlock/page commands also present in HTC's selected Sharp
sequence. This is useful porting/reference code, **not proof that this phone
uses NT35560**: that driver's described Sony panels are 480 pixels wide,
unlike this phone's 540-pixel panel.

A secondary [Sharp LS043T1LX01A listing](https://www.panelook.com/LS043T1LX01A_Sharp_4.3_LCM_overview_21740.html)
describes a 4.3-inch qHD module with NT35565, but no connection to this phone was
established; its indexed listing reports zero datasheet files. It is a search
lead only. Likewise, a generic `NT35510` comment elsewhere in HTC's multi-panel
source is not a reliable identification of this panel.

The next targeted evidence would be existing teardown/replacement-flex photos,
or a carefully implemented ID read through the working driver. ID responses
may still identify only a vendor/module code. The preserved HTC initialization
sequence, power ordering and DSI settings are already useful even without the
exact manual; no new phone access or hardware-register experiment was performed
for this documentation follow-up.

This improves the reference collection, not the demonstrated Linux support.
Board wiring, initialization, firmware interfaces and safe power policy still
need integration and testing.

## Key source links

- [HTCdev download catalog][htcdev] (filter EVO 3D / Rogers).
- [Historical HTC source ZIP URL][htc-source] (retired download; redirects to
  generic HTML, not a usable source archive as of this assessment).
- [Vendor-derived GSM board source][board], [GPIO definitions][gpios],
  [shared Wi-Fi code][wifi-board], [SDIO/power code][mmc-board],
  [Bluetooth rfkill code][bt-board].
- [TPS65200 datasheet][charger-datasheet], [HTC charger driver][charger-driver],
  [HTC battery-management implementation][battery-driver].
- [Current upstream MSM8660 DTSI][soc], [BCM4329 FullMAC binding][wifi-dt],
  [brcmfmac SDIO firmware selection][wifi-driver],
  [Atmel maXTouch driver][touch-driver].
- [MDP4 binding][mdp4], [simple-framebuffer requirements][simplefb],
  [Mesa Freedreno documentation][mesa].
- [KingCobra3D-ICS discussion and original download metadata][kingcobra].
- [Official GSM EVO 3D TWRP page][twrp]. Modern Android ROM "device trees"
  are build configurations; they are not automatically mainline Linux DTS files.

[touchpad]: https://github.com/shr-distribution/linux/tree/tenderloin/6.18/upstream-patches
[touchpad-statement]: https://github.com/msm8227-mainline/linux/issues/5
[touchpad-next]: https://github.com/shr-distribution/linux/commits/tenderloin/linux-next/
[speedy]: https://github.com/tmzt/linux-stable-msm-dtsi
[speedy-account]: https://tmzt.dev/blog/a-modern-port-of-linux-to-a-ten-year-old-qwerty-phone/
[status]: https://linux-msm.github.io/mainline-status/soc/msm8x60
[status-origin]: https://github.com/linux-msm/mainline-status/commit/d520302f08755d7fe6a31188d074ad281b3ad2d9
[icc]: https://lwn.net/Articles/1076462/
[lpass]: https://lwn.net/Articles/1075458/
[gpl-mirror]: https://github.com/Coolexe/shooteru-ics-crc-3.0.16-e733189
[gpl-import]: https://github.com/Coolexe/shooteru-ics-crc-3.0.16-e733189/commit/a64dea85699f46199387c4be58505a47a97cbb5d
[kernel]: https://github.com/DogukanErgun/android_kernel_shooter
[unbrick]: https://github.com/dexter93/HTC-Unbricking-Project
[htcdev]: https://www.htcdev.com/devcenter/downloads
[htc-source]: http://dl4.htc.com/RomCode/Source_and_Binaries/shooteru-ics-crc-3.0.16-e733189.zip
[board]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/board-shooter_u.c
[gpios]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/board-shooter.h
[wifi-board]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/board-shooter-wifi.c
[mmc-board]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/board-shooter-mmc.c
[bt-board]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/board-shooter-rfkill.c
[charger-datasheet]: https://www.ti.com/lit/ds/symlink/tps65200.pdf
[charger-driver]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/drivers/i2c/chips/tps65200.c
[battery-driver]: https://github.com/DogukanErgun/android_kernel_shooter/blob/cm-12.0/arch/arm/mach-msm/htc_battery_8x60.c
[soc]: https://github.com/torvalds/linux/blob/master/arch/arm/boot/dts/qcom/qcom-msm8660.dtsi
[wifi-dt]: https://github.com/torvalds/linux/blob/master/Documentation/devicetree/bindings/net/wireless/brcm,bcm4329-fmac.yaml
[wifi-driver]: https://github.com/torvalds/linux/blob/master/drivers/net/wireless/broadcom/brcm80211/brcmfmac/sdio.c
[touch-driver]: https://github.com/torvalds/linux/blob/master/drivers/input/touchscreen/atmel_mxt_ts.c
[mdp4]: https://github.com/torvalds/linux/blob/master/Documentation/devicetree/bindings/display/msm/mdp4.yaml
[simplefb]: https://github.com/torvalds/linux/blob/master/Documentation/devicetree/bindings/display/simple-framebuffer.yaml
[mesa]: https://docs.mesa3d.org/drivers/freedreno.html
[kingcobra]: https://xdaforums.com/t/rom-jul-6-kingcobra3d-ics-1-6-3-28-631-1-4-0-3-sense-3-6-aosp-aroma.1647674/
[twrp]: https://twrp.me/htc/htcevo3dgsm.html
