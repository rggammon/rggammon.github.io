# Nokia Lumia 920: hardware and experimental Linux support

**Last assessed: 2026-12-30.** This is a hardware/documentation and public-source
assessment, not an installation guide or a supported firmware release.

## Bottom line

The Lumia 920 has an interesting **Linux 6.6-based, USB-connected bring-up
experiment**. The maintainer reports booting, a visible console, USB networking
and Dropbear SSH. Actual source contains Lumia device trees, USB adaptations
and a polling eMMC driver: this is more substantial than a boot-logo demo.

It is **not a complete Linux phone or standalone touch appliance**. Touch input,
Wi-Fi, Bluetooth, native display control, GPU acceleration, audio, cameras and
cellular service are not established by the inspected port. Battery/power
management is a particularly serious unfinished area: the maintainer reports
roughly one hour of battery operation and possible discharge even with USB
connected. Those are reports, not measurements of this handset.

Best near-term role: a supervised USB-connected ARM/Linux development target,
**after** validating recovery, storage and power behavior. For the planned
networked touch/voice appliance, the [Nexus 5X's newer same-SoC community
foundation](../nexus5x/#nexus-versus-lumia-950-what-the-community-fork-changes)
remains the more promising focus.

Boot-chain bypasses and UEFI workaround implementation details are deliberately
outside this report. Their omission does not mean the experimental kernel is
independent of the existing firmware's hardware setup.

## Evidence boundaries

- The owner reports an old Lumia 920 running **Windows Phone 8.1**. No USB
  inventory, model-code readback, battery-health test or Linux boot was performed.
- This assessment targets standard **RM-820/RM-821** Lumia 920 hardware. The
  exact variant of this unit remains unconfirmed. Do not silently substitute
  the different Chinese **920T** hardware or a Lumia 950.
- **Product fact** means a model specification or repair reference, not a
  component read from this particular unit.
- **Source present** means code/DT/configuration was inspected at the pinned
  revision; it does not mean it compiles, probes or works reliably on hardware.
- **Maintainer-reported** results have not been independently reproduced here.
  A configured driver is not itself a working-device test.
- **Not established** means no adequate implementation/test evidence in the
  inspected scope, not that the hardware is inherently impossible to support.

## Hardware identity and documentation

Nokia's [original product sheet][nokia-sheet] specifies a 1.5 GHz dual-core
Snapdragon S4, 1 GB RAM, 32 GB storage and a 4.5-inch 1280 x 768 IPS LCD.
The experimental project identifies **MSM8960**, with two 32-bit Krait CPUs;
[model specifications][specs] identify the **Adreno 225** GPU.

This is a different generation from both the [HTC EVO 3D](../htcevo3d/) and
the [Nexus 5X](../nexus5x/). It is not the MSM8992/Adreno 418 platform used by
the Lumia 950 project. Its board configuration, firmware and drivers are not a
test substitute for the Nexus.

| Area | What is documented | What that documentation does not establish |
| --- | --- | --- |
| Product capabilities | Nokia product sheet: display, memory, connectivity, sensors, camera features and BP-4GW battery | Exact chip IDs, bus wiring or Linux initialization sequences |
| Mechanical repair | [Nokia RM-820/RM-821 service manual][service] and [iFixit repair guides][repair] | A supported Linux hardware abstraction or measured health of this unit |
| SoC foundations | Public MSM8960 DT, Krait startup, clocks, pinctrl, SSBI/RPM and USB code | A complete Nokia board description or power policy |
| Port-specific work | Pinned source, config, commit history, small release assets and project reports | Independent runtime verification, a maintained distribution or storage/thermal qualification |
| Exact peripherals | Some physical capabilities are clear; port DT describes PM8921 | Exact touch, WLAN/BT, audio, camera, NFC and sensor silicon has not been reliably established in this assessment |

Do not fill the peripheral gaps by copying another MSM8960 phone's chip list.
Public product specifications are not board-level datasheets.

## Hardware and support matrix

The **26 rows** below separate hardware capability from port completeness.
Board wiring/firmware remains necessary even where Linux has family drivers.

| Hardware/function | Model evidence | Experimental Linux assessment |
| --- | --- | --- |
| SoC and CPU | Qualcomm MSM8960, two 1.5 GHz 32-bit Krait cores | Two CPUs described; `CONFIG_SMP=y`. A commit is titled "Support dual-core", but both cores online under sustained load is not independently verified. |
| RAM | 1 GB nominal | Memory descriptions exist; this is not a measured usable-memory inventory or a qualified memory map for every revision. |
| Internal storage | 32 GB nominal; eMMC controller described in port | New `easy_mmc` polling driver implements requests and read/write transfers. Filesystem durability, performance and error recovery unverified. |
| Removable storage | No microSD slot | No SD-card escape route for the project; do not mistake SoC SDCC nodes for a physical slot. |
| Display module | 4.5-inch IPS LCD, 1280 x 768 marketed orientation | Source's console uses a 768 x 1280 preconfigured buffer. No exact panel driver, modeset, reset or power sequencing established. |
| Display controller / DSI | MSM8960 display-family hardware | MDP4 and 8960 DSI-PHY options are enabled, but inspected board trees have no connected native display pipeline. |
| Backlight | Physical display capability | No Lumia-specific brightness/power integration established; inherited visible output is not proof. |
| Touchscreen | Capacitive, high-sensitivity touch is a product feature | No touchscreen node in the inspected Lumia trees. Exact controller and working input path remain unknown. |
| GPU | Adreno 225 in standard Lumia 920 specifications | [Checked kernel catalog][gpu-catalog] has 200/201/220 entries, not an explicit 225 entry; board has no GPU node. No complete kernel/Mesa path demonstrated. |
| USB connector / PHY | Micro-USB; source describes MSM8960 high-speed ULPI/ChipIdea | Device mode and USB networking are reported; controller/PHY modifications are present. Host/OTG and reconnect/suspend behavior not established. |
| USB repair assembly | [USB port and main microphone are serviced together][usb-repair] | More modular than the Nexus 5X's soldered port; replacement availability/quality is not guaranteed. |
| Wi-Fi | Nokia specifies 802.11 a/b/g/n and hotspot capability | No WLAN board/firmware path demonstrated. Generic `WCN36XX=m` does not identify the actual radio or prove connectivity. |
| Bluetooth | Nokia product sheet lists Bluetooth 3.1 | Generic BT options are present; Nokia transport/firmware integration and pairing not established. |
| Cellular modem | GSM/WCDMA/LTE capabilities, variant-dependent bands | No functional Linux telephony stack demonstrated. SoC modem presence is not calls, mobile data or emergency-call support. |
| GNSS | Nokia specifies A-GPS/GLONASS | No position-fix evidence or Nokia integration established. |
| Audio and microphones | Speaker, earpiece, 3.5 mm jack; Nokia advertises three microphones | No Nokia sound-card/codec routing and calibration demonstrated. USB networking/SSH is not voice-satellite readiness. |
| Rear camera | PureView/OIS/Carl Zeiss module; marketed as 8.7 MP | Exact sensor/actuator IDs not established; no Lumia capture/OIS pipeline demonstrated. |
| Front camera | 1.3 MP in model specifications | Exact sensor and working Linux capture not established. |
| Accelerometer / compass / gyro | All listed by Nokia | No corresponding Nokia sensor nodes or readings established; exact chips unknown. |
| Proximity / ambient light | Both listed by Nokia | No corresponding board integration or readings established. |
| NFC | Product capability | Exact controller, firmware and working Linux NFC path not established. |
| PMIC and regulators | Port describes PM8921, SSBI and RPM resources | Source exists and PMIC response is reported. One board's PM8921 include is commented out; no complete rail policy established. |
| Battery / fuel gauge | Integrated **BP-4GW, 2,000 mAh**, replaceable with disassembly | No validated Linux state-of-charge, pack-temperature or shutdown policy established. Age/condition of this unit unknown. |
| Wired / Qi charging | Qi is integrated; wired charging is a product feature | Project-level charging work is not a validated Linux charger/gauge implementation. Safe sustained charging and Qi operation under Linux not demonstrated. |
| Thermal / CPU power | TSENS calibration nodes; RPM/SPM/cpufreq options | No thermal-zone/trip policy in the inspected board trees; Krait clock-controller option is disabled. Maintainer explicitly reports unfinished RPM/clock work and high drain. |
| Buttons / vibration / RTC | Physical keys, vibration; PM8921 include has keypad/RTC/ADC descriptions | Keypad block is commented in the simple board; vibrator disabled in PMIC include; include itself is commented there. Working input/RTC cannot be inferred from those definitions. |

The internal battery and USB assembly have published repair procedures. That
makes preservation plausible, not prolonged Linux use safe by default. Do not
charge or operate a visibly swollen, leaking, damaged or overheating battery.

## What exactly was the experimental port?

| Stack | Inspected baseline | Assessment |
| --- | --- | --- |
| Stock Windows Phone | Owner reports 8.1; original product shipped with 8 | Existing device state, not inspected or modified here. Obsolete OS is not evidence of a supported modern secure appliance. |
| Current vanilla Linux | [v7.4 ARM Qualcomm DT directory][upstream-dt] at `87b69755cfd30f028f8f8822a7f1ea88036f7d88` | MSM8960 family/other-board definitions exist; no Lumia 920-named board file in that complete directory check. Family support is not a Nokia port. |
| Experimental fork | [UEFI-code/linux-6.6-lumia920][kernel], `try`, `9872e9316212490b7db8e3371fa1d63bd3394cc5` | Actual Makefile is **6.6.0**, not a current 6.6.y maintenance release. Source adaptations and reported USB/SSH bring-up, incomplete peripherals/power. |
| Related project | [UEFI-code/LumiaToy][toy], `2a256c84102e33a15f0d93e069f1b8b21ad93c3e` | Companion project with prebuilt artifacts/initramfs; not a separate complete Linux distribution. Workaround details excluded here. |

### Source and activity

The inspected kernel history has **82 commits**, starting with a standalone
"First Upload" on 2026-08-01. Later commits add board descriptions, USB changes,
PMIC work and eMMC transfer fixes; the latest default-branch commit is a README
update on **2026-08-11**. The companion's latest inspected commit is
**2026-08-12**. Neither repo was marked archived, but that is not evidence of
continuing maintenance or an active support team in December.

This assessment compared the kernel's first upload with the pinned head.
**That initial upload is not a verified vanilla Linux tag**: no claim is made
that the resulting diff contains every downstream modification.

Two kernel release sets exist:

- **v1.0.0**, published 2026-08-02: kernel artifact and tiny-board DTB.
- **v1.1**, published 2026-08-07: kernel artifact and simple-board DTB.

Critically, **v1.1 points to `f6a9a9b3991a1b2fa3f6099a7e004af843d2520d`,
before the later August 8-10 polling-eMMC work and fixes**. Do not assume its
downloaded kernel includes everything described at the latest source revision.
Neither set is a complete phone OS image. No release binary or companion
initramfs was downloaded, built or executed for this assessment.

### How complete was it?

| Capability | Evidence at the pinned source | Completeness judgement |
| --- | --- | --- |
| Boot into Linux | Maintainer reports boot; board/config source and published kernel assets exist | Credible bring-up report, not reproduced on this unit. |
| Second CPU | Two Krait nodes, SMP configuration and dual-core commit | Intent/code present; exact DT choice and runtime CPU state not demonstrated here. |
| Visible kernel console | [`lumiafb.c`][console] actually renders characters into a preconfigured display buffer | More than a static logo, but not native panel control or proof of a normal interactive graphical framebuffer. |
| USB gadget | [ChipIdea controller][usb-controller] and [ULPI PHY][usb-phy] adaptations; device-mode DT | Implemented/reported, still dependent on existing hardware setup and unqualified for lifecycle/power behavior. |
| USB networking | README reports NCM/RNDIS; config enables gadget networking | Useful reported wired connectivity. NCM function is modular, RNDIS built-in: matching userspace/modules matter. |
| SSH userspace | README reports Dropbear access; companion has an initramfs artifact | Reported shell, not a reproduced distro/rootfs build or a security-reviewed network appliance. |
| eMMC | [`easy_mmc.c`][emmc] and matching enabled board/config path; later transfer/stop-command fixes | Real implementation, **polling-only, no IRQ/DMA**, oriented to bring-up. Not qualified for writes to valuable storage. |
| PMIC / regulators | Tiny tree and shared SoC descriptions; extra [`pm8921.dtsi`][pmic] | Partial and inconsistent between board paths. PMIC register access is not charger/gauge/power-policy completeness. |
| Thermal / power | TSENS nodes, generic config; explicit maintainer warning | Major unfinished area. Approximate one-hour drain and discharge on USB are reports, not measured thresholds. |
| Native display / GPU | DRM/MDP4/DSI config, but no board pipeline/GPU node and no exact A225 catalog entry | No demonstrated accelerated or independently initialized display path. |
| Touch / buttons | No touch node; commented keypad/PMIC include in simple board | Not an established standalone touch interface. |
| WLAN / Bluetooth | Generic driver options only in inspected configuration | No demonstrated wireless networking or pairing. |
| Audio / sensors / NFC | No exact Nokia integration in inspected board descriptions | Not demonstrated; not solved by compiling generic drivers. |
| Cameras / modem / GNSS | Product hardware capabilities; no port operation evidence | Not demonstrated; substantial separate integration projects. |

**Overall: an early development platform with reportedly useful USB networking
and shell access, plus partial storage/PMIC work.** It is considerably short of
a complete handset. A single percentage would conceal the difference between
"Linux runs" and "the phone's display, input and power lifecycle work."

### Two board descriptions, not one finished hardware inventory

The source contains:

- [`lumia920.dts`][tiny-dt]: a hand-written tiny tree with CPUs, memory,
  interrupt/timer, GPIO, clock/RPM/PMIC, storage and USB descriptions.
- [`lumia920-simple.dts`][simple-dt]: a board description using the shared MSM8960
  include, with TSENS, polling eMMC and USB device mode.

The tiny tree's standard SDCC1 node has `status = "disable"`, not the usual
`"disabled"` value. The simple tree instead enables a **separate**
`qcom,msm8960-easy-mmc` node while inherited standard SDCC1 stays disabled.
These are different storage paths; do not treat a source node as runtime proof
or combine both board files indiscriminately.

The simple tree comments out its PM8921 include and keypad definition. The
existence of an ADC/RTC/keypad-rich PMIC file elsewhere therefore does **not**
prove those devices are instantiated by that build.

The [saved configuration][config] is a large multi-platform configuration,
not a minimal proven Nokia recipe. For example, it enables DRM and several
unrelated input/battery drivers, but disables `CONFIG_KRAITCC` and
`CONFIG_QCOM_PM8XXX_XOADC`. Configuration entries cannot substitute for
connected DT resources, firmware, matched modules and actual tests.

## Practical reuse assessment

| Intended role | Current outlook | Missing gates |
| --- | --- | --- |
| Preservation of stock handset | Sensible first step | Confirm model/software and battery condition; preserve data/firmware through an appropriate separate workflow. |
| USB-connected Linux learning target | Most credible Linux role | Reproduce exact build/rootfs, reliable USB shell, safe recovery and bounded power behavior. |
| Wired headless service | Conceivable experiment, not currently dependable | Clock/RPM/thermal/charging lifecycle, watchdog/recovery, trustworthy userspace and sustained USB tests. |
| Standalone touch terminal | Not ready | Native usable display and touch, backlight control and reliable lifecycle. |
| Wi-Fi touch appliance | Substantially incomplete | All touch-terminal gaps plus exact WLAN wiring/firmware/calibration and connectivity tests. |
| Voice satellite | Substantially incomplete | Audio capture/playback/routing/calibration plus networking and safe continuous operation. |
| Daily-driver cellular phone | Not supportable from present evidence | Modem/telephony, cameras, location, power, lifecycle and modern OS/security integration. |

A cable is **not** a substitute for power management. The maintainer's own
drain warning rules out calling this an unattended always-on appliance today.
The source's eMMC write support is likewise not a reason to experiment on the
only copy of personal data.

## What to establish before any experiment

1. Confirm the exact RM model and current stock state; assess the aged battery
   and USB connector without assuming that this unit matches the author's.
2. Preserve important data and establish an exact-model recovery path. Firmware
   availability is not yet verified here; no 920 recovery image has been archived.
3. Pin a coherent kernel/DT/config/initramfs combination. Reproduce compilation
   before claiming source support; do not equate v1.1 with the later head.
4. Use bounded supervised tests and RAM-based userspace first; avoid mounting
   valuable eMMC filesystems writable while qualifying the polling driver.
5. Record measurable milestones: kernel identity, online cores, USB reconnects,
   sustained shell/network transfers and current/temperature behavior.
6. Resolve power/thermal and storage reliability before long sessions, then
   decide whether touch/audio/wireless integration justifies a separate project.

No bootloader unlock, flashing, disassembly or phone-side action is authorized
or implied by this documentation update.

## Sources and preservation

The public page contains original analysis and source links, not copied
manuals, firmware, calibration or unique handset identifiers. Small GPL kernel
source snapshots, their exact paths/commits/hashes and project/release metadata
are preserved privately for reproducibility. That archive is **not** a full
kernel checkout, a recovered handset backup or a bootable build environment.

Primary sources: [Nokia product sheet][nokia-sheet],
[RM-820/RM-821 service reference][service], [iFixit repairs][repair],
[pinned kernel README][kernel-readme], [kernel releases][releases] and
[current upstream board directory][upstream-dt]. The [secondary model
specifications][specs] help identify MSM8960/Adreno 225 and camera resolution;
they do not identify every component in this particular unit.

[nokia-sheet]: https://manager.presspage.com/content/uploads/632/lumia_920_datasheet_final.pdf
[service]: https://www.manualslib.com/manual/3786293/Nokia-Lumia-920.html
[repair]: https://www.ifixit.com/Device/Nokia_Lumia_920
[usb-repair]: https://www.ifixit.com/Guide/Nokia+Lumia+920+USB+and+Microphone+Replacement/33186
[specs]: https://www.gsmarena.com/nokia_lumia_920-4967.php
[kernel]: https://github.com/UEFI-code/linux-6.6-lumia920/tree/9872e9316212490b7db8e3371fa1d63bd3394cc5
[kernel-readme]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/README.md
[toy]: https://github.com/UEFI-code/LumiaToy/tree/2a256c84102e33a15f0d93e069f1b8b21ad93c3e
[upstream-dt]: https://github.com/torvalds/linux/tree/87b69755cfd30f028f8f8822a7f1ea88036f7d88/arch/arm/boot/dts/qcom
[releases]: https://github.com/UEFI-code/linux-6.6-lumia920/releases
[tiny-dt]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/arch/arm/boot/dts/qcom/lumia920.dts
[simple-dt]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/arch/arm/boot/dts/qcom/lumia920-simple.dts
[config]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/arch/arm/configs/lumia920_defconfig
[console]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/drivers/video/fbdev/lumiafb.c
[usb-controller]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/drivers/usb/chipidea/ci_hdrc_msm.c
[usb-phy]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/drivers/phy/qualcomm/phy-qcom-usb-hs.c
[emmc]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/drivers/mmc/host/easy_mmc.c
[pmic]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/arch/arm/boot/dts/qcom/pm8921.dtsi
[gpu-catalog]: https://github.com/UEFI-code/linux-6.6-lumia920/blob/9872e9316212490b7db8e3371fa1d63bd3394cc5/drivers/gpu/drm/msm/adreno/adreno_device.c
