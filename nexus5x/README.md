# Nexus 5X: hardware and Linux prospects

**Updated January 1, 2027. A modern Linux kernel and
short USB shell, protected eMMC reads and touch-controller discovery have now
been demonstrated through temporary RAM boots.
The phone is back on final stock Android, bootloader unlocked; no custom
kernel, recovery or root filesystem was flashed.**

This is a dated, evidence-based handoff for a Google/LG **Nexus 5X**, codename
**bullhead**, model **LGH790**. It is not the Nexus 5 (`hammerhead`) or Nexus 6P
(`angler`). Those devices' images and hardware results are not interchangeable.

**Bottom line, revised after the same-SoC Lumia comparison:** this is a much better starting point than the
[HTC EVO 3D](../htcevo3d/), with ARM64, an upstream board DT and an experimental
mainline-based kernel package. A recently active community fork now provides
concrete MSM8992 display/PHY, PCIe, GPU and PMI8994 battery-driver work absent
from the vanilla baseline. **The first bring-up milestone is achieved: one CPU,
persistent logs, a bidirectional USB shell, basic eMMC reads and Synaptics
controller/function discovery. A useful powered touch appliance
still needs substantial board adaptation and validation.** See the
[Lumia comparison](#nexus-versus-lumia-950-what-the-community-fork-changes).

**Current decision:** retain the demonstrated **single-core** configuration.
Multicore/PSCI experiments are deferred; keep the alternatives below for a
manual reassessment if community work advances during **2027**. Display, real
touch input and networking can be investigated without first solving SMP.

The hardware-tested source checkpoint is preserved in **[rggammon/nexus5x-linux][nexus-fork]**,
branch **`bullhead-bringup`**, commit
**`382cf9cf68c7978ccb0bdb492451985e407fbecd`**.
[Restart/build instructions][nexus-tools] accompany the exact kernel changes.
This is a research checkpoint, not a supported OS release or an instruction to
flash the phone. Raw device records and firmware stay in the owner's private archive.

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
- **Local native test:** actually observed in the bounded custom-kernel tests
  below; never inferred from Lumia reports, a successful compile or a logo.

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
| Storage | Native SDHC1 identified `016G72`, **15,758,000,128 bytes (14.7 GiB)**, 46 GPT partitions; R12 verified two protected direct reads. Full-speed/endurance/write tests remain unperformed. |
| Current Android | **8.1.0, OPM7.181205.001**, security patch **2018-12-05** |
| Current kernel | Vendor **3.10.73-g89fd15db99aa** |
| Bootloader / radio | **BHZ32c** / **M8994F-2.6.42.5.03** |
| Security state | **Unlocked/orange**, after separately authorized unlock and factory reset. The December 30 locked/green inventory is historical. |
| Battery | Nominal 2,700 mAh internal replaceable pack; stock reports capacity and temperature. Reached 100% after charging; pack condition/capacity not independently measured. |
| Installed alternatives | None. The final Google build satisfies the checked unofficial Lineage build's firmware prerequisite, not its complete installation requirements. |
| Native Linux testing | Linux **7.3.0-rc2-bullhead-diag**, one CPU, logs, USB shell, protected eMMC reads and RMI controller/functions through `fastboot boot`; stock Android restored after each test; no partitions flashed |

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
Our image includes both diagnostic variants; the recovered runtime model was
**LG Nexus 5X rev 1.01 (RAM diagnostic)**. This establishes the tested image
selection, not a universal rule for every Nexus 5X.

## Preserved bring-up checkpoint: what worked and what did not

The [kernel fork][nexus-fork] is a direct fork of `giannoccarol/linux`, not the
Lumia Android ROM/device repository. It starts at the exact previously compared
Lumia pin **`0d7630265ee36b120c43c294e3f1492869a97c64`**, then preserves:

- [Kernel/DT corrections][nexus-kernel-commit]:
  **`fb9342a6093da17a97668cb0e7d0cd37ada99fc1`**.
- [Portable diagnostic tools and handoff][nexus-tools-commit]:
  **`3b0c3dbe6e0a1339a80c148b49fde879ea33fe5e`**.
- [Staged eMMC/touch discovery checkpoint][nexus-discovery-commit]:
  **`382cf9cf68c7978ccb0bdb492451985e407fbecd`**.

The tools include the native console-independent PID 1, static BusyBox shell
configuration, build/packaging/host tests, physical-port capture and local
stock-DT extraction. Stock firmware/DT binaries, calibration and identifying
logs are not in the public repository.

### Measured progression

| Diagnostic | Result on this Nexus |
| --- | --- |
| Stock control | Original final Google boot image temporarily booted successfully; ordinary installed-stock boot restored afterward |
| R1 | **Do not boot.** Static review found a missing 11 MiB stock modem-memory tail and first-page protection; retained privately as superseded evidence |
| R2 | Modern kernel ran on one CPU and attempted `/init`; shell init exited/panicked. Automatic panic reboot restored stock; custom log recovered without root |
| R3 | Static C PID 1 ran **without a console**, emitted three heartbeats about five seconds apart and requested reboot; no error/panic in the new log |
| R4 | OPP/MPM prerequisites, IRQ topology and deferred retries corrected; pinctrl/SPMI/RPM domains bind, GCC exposed missing GDSC support |
| R5 | GDSC/GCC/UART/DWC3/serial-gadget drivers bind; **host USB still absent**, showing that driver readiness is not physical enumeration |
| R6 | Nexus stock-backed routing, PHY tuning/PLL, resets and clocks supplied; host detected **0525:a4a7** and opened **ttyACM0**. No data/shell claim; capture hot-unplug ENODEV bug subsequently fixed |
| R7 | **Short bidirectional USB shell passed:** BusyBox ash prompt, one complete read-only kernel/CPU query, child exit status 0, normal stock recovery. Capture completed successfully |
| R8 | SDHC1/card/46 GPT partitions identified; helper incorrectly assumed `mmcblk0` rather than the DT's `mmcblk1`, failing before block access. Stock recovered |
| R9 | Corrected eMMC-only helper candidate; **not booted** because the owner selected combined touch discovery |
| R10 | Combined kernel/USB/control/recovery worked; host tty permissions and a 2151-byte command versus ash's 1024-byte line limit prevented staged subsystem tests |
| R11 | Packaged RAM script loaded both driver stacks. eMMC enumerated; Synaptics PLG551 F01/F12 bound and an input device registered. Explicit queries failed on one-hop MMC and `rmi` versus `rmi4` sysfs assumptions; stock recovered at the 90-second window |
| R12 | **Both explicit queries passed:** protected direct eMMC reads and complete physical-controller RMI identity/functions. Shell exit **0 at 8.513 seconds**, normal stock recovery and uniquely new log; no panic, flash or eMMC data write |
| R13 | **Native gauge telemetry passed:** 4,362,614 uV, +178,374 uA, 25.0 C, 99%, unknown battery model. PCIe stopped at AUX readiness; generic PMIC drive-strength also failed. Stock recovered without panic |
| R14 | Gauge repeated (4,362,920 uV, +169,829 uA, 25.2 C, 100%). Correct PMIC property removed its error, but 500 us AUX readiness still failed. Later GCC samples showed the branch/root ON. No endpoint or radio firmware reached; normal stock recovery |
| R15 | Gauge passed; TSENS observed **29 C**, calibration mode **3** (not independently calibrated). **No DRM card:** NULL component-list Oops before buffer allocation. Supervisor requested reboot at 15.843 s but shutdown did not complete; owner Power recovery and expected stock state verified. Do not repeat unchanged |
| R16 | **Headless stepping stone passed:** real MDP5 v1.10/MSM DRM bound; 1080x1920x32 buffer, pitch4352, 8,355,840 bytes, CPU-pattern verification. Gauge + monitor-only 30 C observation passed. Shell exit0 at10.500 s; automatic stock recovery, no Oops/panic. No pixels/scanout tested |
| R17 | **5 ms AUX timing retry remained negative:** -EBUSY before endpoint or radio power/firmware. Later AUX CBCR/root samples again ON; not final-poll state. Gauge and automatic stock recovery passed; no Oops/panic |

The actual R7 response, distinct from command echo:

```text
N5X-USB-QUERY-BEGIN
7.3.0-rc2-bullhead-diag
0
N5X-USB-QUERY-END
```

The host received **261 serial bytes**. A uniquely new **820-line** kernel
log, checked against pre-test fingerprints, confirms native PID 1, the single
USB-shell child, clean exit and reboot. Prior logs were not mistaken for new
success even though the kernel version stayed the same.

### Peripheral blocker checkpoint: gauge, Wi-Fi, display and audio

R13/R14 cleared **native PMI8994 telemetry**, not battery management. Voltage,
charging-positive current, temperature and SOC were readable twice. Model
`unknown` is expected without battery-ID/profile selection; no battery profile,
design capacity or charger policy was supplied. Mandatory gauge memory-interface
and sensing-control writes still occur, so this is not an entirely read-only
PMIC experiment. Health/status, calibration, charging and endurance remain unverified.

**Wi-Fi's first blocker is PCIe AUX readiness, before radio power or firmware.**
The correct PMIC-specific `qcom,drive-strength` removed the pin error; its
1.8 V S4 source was retained. Extending only the matching AUX check to the vendor's
500 us budget did not fix readiness. Later samples showed enabled AUX CBCR
`0x1ad4=0x1`, root CMD `0x1b00=0`, CFG `0x1b04=0x2001` and valid M/N/D values.
This narrows timing/validation investigation; it does not demonstrate dead Wi-Fi
hardware or justify bypassing halt checks. Stop blind retries and move to
display/audio. Locally readable stock Wi-Fi files are not native ath10k
containers: renaming one to `firmware-6.bin` does not establish API compatibility
or correct owner-specific board/calibration data. No association test was reached.

R17 tested a separately approved **5,000 us AUX enable polling budget**, with
all status checks mandatory, display disabled and no radio firmware. It still
failed with **-EBUSY** before endpoint discovery or WLAN power callback; gauge
and automatic stock recovery passed without Oops/panic. Later sequential
register logging again showed CBCR0x1 and rootCMD0, but these are **not final-poll
values**. Do not increase atomic busy-waits blindly: next capture raw final-poll
and immediate register state together before printk alters timing, and inspect
check/status semantics. This negative result narrows the simple timing hypothesis;
it neither rules out all timing/ordering issues nor establishes broken hardware.

**Display's first measured blocker was software and is now cleared.** R15
loaded the display modules, but with all interfaces/GPU disabled,
`msm_drv_probe` passed a NULL match list to `component_master_add_with_match`,
which dereferenced it and Oopsed. No primary DRM card or buffer was created.
This needs a genuine standalone binding/cleanup path or supported interface,
not a fake panel/component or a success-shaped fallback. The supervisor
requested reboot at **15.843 s**, but shutdown did not finish; owner Power
recovery was required, then stock Android/kernel/unlocked state and a uniquely
new log were verified. Do not repeat R15 unchanged. The shutdown blocker remains
separate; the Oops is not by itself proof of its cause.

R16 implemented genuine standalone DRM/KMS binding when the component list is
empty, skipping only aggregate bind/unbind and pairing removal correctly.
Component-backed MDP4/MDP5/DPU boards retain aggregate handling. The actual
kernel bound **MDP5 v1.10**, created a primary DRM card, allocated/mapped a
**1080x1920x32** buffer (**pitch4352**, **8,355,840 bytes**) and verified its CPU
pattern. Gauge and monitor-only **30 C** TSENS observations passed. Shell
exit0 at **10.500 s** was followed by verified automatic stock recovery without
Oops/panic. This clears the bounded headless precursor to **actual panel output**:
next port exact Nexus panel power/init and demonstrate changing pixels.
DSI/panel/bias/backlight and PCIe were disabled in R15/R16. A successful buffer
test must explicitly say `output_tested=0`: no scanout or pixels claim.
The fork's built-in-only IOMMU references MMCC helpers, so MMCC must also be
built in. Clock/IOMMU setup may occur before USB/gauge checks; the DRM query
remains staged, with no halt bypass or fake successful provider.
Exact vendor panel wiring is reset **GPIO78**, TE10, L22 **3.1 V**, L25 **1.8 V**,
DW8768 **+/-5.5 V** and WLED strings 0/1 at **15 mA**. OnePlus initialization
and a retained bootloader splash are not substitutes for fresh Nexus pixels.

**Audio's memory/firmware gate is now concrete:** matching stock ADSP files
are locally readable. The MDT's loadable segments are relocatable and span
**20 MiB**, preferred address range `0x0c800000-0x0dc00000`. The inherited
`0xc9400000` carveout is outside this Nexus's observed `0-0x7fffffff` RAM.
Choose and validate a fresh, nonconflicting reservation and all relocated
segment bounds before any firmware/PAS attempt; preserve all stock modem
reservations. No DSP firmware execution, SLIMbus/codec binding or sound was tested.

Additional safety unknowns remain **SoC thermal calibration** and **USB-C
source/current detection**. R15 adds one monitor-only TSENS zone without trips
or cooling actions, read-only QFPROM and no raw NVMEM sysfs. Its temperature
observation must remain labelled calibration-not-verified, not thermal policy.
R15 observed **29 C**, with normalized calibration mode **3**; neither
independent temperature calibration nor thermal/charging policy was validated.
R16 repeated a **30 C** observation with the same limits.
Keep single-core operation and the unchanged 90-second supervisor boundary;
every changed image still requires its own owner approval and physical recovery readiness.

### Exact restart point

The latest successful combined eMMC/touch checkpoint, **R12**, is **3,522,560 bytes**, SHA-256
**`b3648b6efd26bdb5cb747406b1c011c1d38af6ab4ef6ea6eae19dac40bc74630`**.
Its portable tools have **37 passing host tests** and repeatable packaging.
It keeps the R7 supervisor and explicitly loads MMC first, then QUP/RMI from a
short `exec` launcher for a RAM script. No drivers are automatically loaded.

- **Storage:** verified internal `mmcblk1` controller path and major/minor,
  kernel read-only flag **1**, two aligned **4096-byte direct reads**, identical
  results. Raw block contents are not printed and no storage filesystem is
  mounted. The controller is limited to **50 MHz** with HS400 omitted; the
  kernel's HS200 label does not prove full-speed reliability or throughput.
- **Touch:** physical **f9924000 I2C / address 0x20**, manufacturer **1**,
  product **PLG551**, firmware **2171758**. Functions **01, 12, 1a, 34, 51, 54,
  55** enumerated. F01/F12 bound on R11 and R12; contact/release/coordinate,
  gesture and multitouch tests have **not** been performed. F34's appearance in
  the controller table is not firmware flashing; its driver remains disabled.
- **Recovery:** R12 exited the supervised shell cleanly and restored expected
  stock Android/kernel/unlocked state. Initial DropBox retrieval was too early;
  a delayed read-only retry obtained exactly one new log without another boot.

The earlier hardware-tested **R7** USB-only image was **2,871,296 bytes**, SHA-256
**`6a651cdb50ac620175d9baec988d8d082220edc45923f32709b9385597592b2b`**.
The committed portable recipe reproduced these exact bytes with the recorded
toolchain and local private stock validation inputs; **26 included host tests
passed**. The earlier experimental harness had additional log-selection tests
that remain in the private archive. No double clean kernel rebuild or broad
upstream regression suite is claimed.

R12 intentionally omits network/display/audio, CPU scaling/idle, system
suspend and charger/gauge drivers. Its root USB shell is unauthenticated
and only suitable for the trusted attached development host. Proc/sysfs are
mounted read-only; arbitrary root-shell commands are still not harmless.

Native PID 1 requests reboot when the child exits or after a **90-second
monotonic window**, without blocking on a stuck child. This is **not a hardware
watchdog or guaranteed recovery**. Both short clean-exit and 90-second
recovery paths were measured; that does not guarantee recovery from a hung driver.
All owned ADB/capture helpers were stopped after each test.

To resume, use the pinned [tools documentation][nexus-tools]. Prepare the
owner's original stock boot image locally for validation, install the recorded
ARM64 build tools, obtain the official pinned GPL BusyBox source, and rebuild
outside the checksum-tracked archive. A different toolchain may fail the tested
binary identity check; a new binary needs its own validation and approved test.
Keep the bounded USB-shell/stock-recovery control and validated staged queries. Do not flash storage
or copy Lumia ROMs, firmware, battery policy or calibration.

### Future work and stop conditions

| Priority | Work and proof needed |
| --- | --- |
| Reliable diagnostics | Repeat short boots; inspect remaining RPM interconnect **-6** votes and disabled suppliers. Test longer USB transfers/replug only as separately bounded experiments |
| Power before prolonged use | Audit driver probe writes; establish Nexus temperature readings and BL-T19 ID/profile, FUSB301 source/current detection and SMB1358 ownership. Validate conservative primary charging, missing/stale-data inhibition, termination/fault/unplug and low-battery shutdown |
| Storage | Initial capacity/protected direct-read gate passed. Retain conservative limits; larger reads, speed/endurance and all writes/filesystems remain separate work |
| Display and touch | RMI controller/F01/F12 gate passed; real coordinates/events still untested. Translate JD35695B commands/reset/TE, DW8768 bias and WLED; prove changing CPU-rendered DRM pixels. GPU is not a prerequisite |
| Wi-Fi | PCIe0/QCA6174 enable/reset/power, correct device firmware/board data; prove association, traffic and reconnect, not just probe |
| Audio | Nexus ADSP memory/firmware, WCD9330 and microphone/speaker routes/calibration; prove real capture/playback |
| CPU efficiency and optional features | **SMP/PSCI work deferred; retain one core.** Preserve vendor startup, spin-table and PSCI-shim alternatives for a 2027 reassessment. cpufreq/idle/suspend, GPU/Mesa, nanohub, cameras and telephony remain separate, unverified work |

For battery/charging/thermal support, a rough planning allowance is **six
milestone builds, perhaps 8-15 image revisions including debugging**, plus
tests that reuse an image. This is not a measured estimate or promise. Full
multicore/suspend efficiency is less predictable. The Lumia charger currently
falls back to reduced charging when temperature reads fail; our initial Nexus
policy should inhibit charging when identity/temperature cannot be established,
not assume that fallback is safe.

No hours-long or unattended custom-Linux operation is justified yet. Do not
deliberately overheat, freeze or deeply discharge the old battery to test
software fault logic; use mocks and appropriate controlled validation.

## G4 and OnePlus 2: better prior art, not interchangeable phones

**Additional source research: January 1, 2027. No new phone boots or firmware
operations were performed.** This is source-only evidence, separate from the
R7-R12 runtime checkpoints. The goal is to locate big blockers, rather than
maximize the number of easy feature badges.

### Pins and evidence quality

| Source | Exact baseline / what it establishes |
| --- | --- |
| [G4 mainline introduction][g4-mr] | MR 4344, merged September 29, 2023; head `83f63d1c1b55fcb3a83966438cea6c86e2f4881c`. Maintainer reports pmOS boot and SSH over USB; recipe selects `linux-postmarketos-qcom-msm8994` |
| [G4 device documentation][g4-wiki] | Archived page explicitly lists **mainline boot, USB network and storage working**, versus downstream touch/display claims. Not an independent local test or a six-core/display proof |
| [OnePlus kernel][op2-kernel-pin] | `msm8994-mainline/linux`, `perf`, `b5e4837044db69b14f4e6b25a7ed8d735f3e8945`; concrete panel/storage/SoC source already substantially inherited by our Lumia baseline |
| [OnePlus Android device project][op2-device-pin] | `5685d6f08192f183befc098ea500840fe158c0b3`, `lineage-23.2`; actual build manifest, feature configuration and **lk2nd-prefixed boot packaging**, not just a repository title |
| [Community lk2nd][peer-lk2nd-pin] | `6f61e0076304889551ba8daceb09cff6044a2385`, branch `oneplus2`, December 22, 2026; actual MSM8994 CPU startup, spin-table handoff and a firmware-specific hypervisor PSCI payload |

The [old OnePlus wiki][op2-wiki] describes a **2021 vendor-3.10** port with
USB networking/SSH/touch and missing Wi-Fi/DRM. It must not be read as a current
status matrix for the separate modern kernel. Conversely, the current
mainline Android source/configuration was inspected but not built or run on a
OnePlus here, and no independently verified full-feature release was obtained.
The G4 and OnePlus discoveries are source-backed prior art plus clearly labeled
maintainer reports, not new Nexus hardware support.

### Storage: a stronger, relatively bounded first experiment

The [current G4 DT][g4-peer-dt] enables SDHC1 with **L20 as vmmc** and **S4 as
vqmmc**, non-removable eMMC and HS400. The [OnePlus DT][op2-peer-dt] uses the same
supply roles. This reinforces the existing Nexus controller/regulator starting
point; it does not justify copying another board's voltages, tuning or memory
map without checking Nexus vendor data.

The G4 board file and OnePlus JDI panel driver in the pinned `perf` source are
byte-identical to the corresponding inherited Lumia-baseline files. The whole
OnePlus board is **not** byte-identical: the inherited Lumia snapshot adds active
interconnect tags to its CPU descriptions. No hidden new full G4 port needs to
be imported to obtain those existing drivers.

An informative first storage test would identify the actual part/capacity and
perform bounded reads without filesystem mounts or partition writes. If it
fails, record whether it is power, reset/tuning, interconnect or actual I/O.
Controller probing still performs setup/mode commands; "no data writes" is not
"no hardware state changes". Do not import the old experimental G4 patch as a
complete board recipe.

### Display/touch: OnePlus is the closer reference

The [OnePlus display source][op2-peer-dt] wires MDP5, DSI0, the 20 nm PHY,
four data lanes, TE pinctrl and PMI8994 WLED to the
[JD35695 command-mode driver][op2-panel-pin]. Its kernel fragment enables the
actual DRM/MDP5/DSI/panel/IOMMU and RMI4 I2C/F12 drivers.

This is a better implementation template than the Lumia's dual-DSI Samsung
panel. It is **not the Nexus JD35695B module**: reset GPIO, commands, timing,
supplies and the Nexus's external DW8768 bias still need their own adaptation.
The G4's documented mainline results do not fill that display gap.

Touch can be investigated without claiming a working display: first read the
Nexus controller identity/RMI function table, then observe real finger-down,
movement, release and coordinate range over USB. Audit panel/shared-power
dependencies first. Keep the controller's existing firmware; do not enable
RMI reflashing to make the test work.

Display gates should separately identify multimedia clocks/power/IOMMU or
component-assembly failures, then correct panel rails/reset/bias/commands, then
**moving CPU-rendered pixels after a fresh initialization**. A retained Google
splash, backlight or successful driver probe is not success. GPU acceleration
is not needed for this initial result.

### PSCI and multicore: deferred; retain single-core

**Owner decision, January 1, 2027:** leave this uncertain area aside for now,
keep `maxcpus=1`, and focus on other hardware topics. The PSCI shim remains an
interesting research option, not an approved experiment. Reassess manually if
relevant community work advances during 2027; no scheduled monitoring or
promise of a future fix is implied.

#### What is actually missing

PSCI is a firmware-provided CPU/power-management interface, not a feature that
Linux automatically obtains from the Snapdragon 808. The Nexus board DT
removes the PSCI node because the stock-firmware path is documented as
unsupported, while inherited CPU nodes still name `psci`. No usable **native
PSCI** interface has been established on this phone. This research did not
probe every firmware version or execute a PSCI shim.

That does **not** mean the hardware cannot run multiple cores: stock Android
showed six online. The [vendor CPU operations][vendor-cpu] use
`qcom,8994-arm-cortex-acc`, [SCM boot services][vendor-scm] and SoC-specific
power sequencing instead. The R7 native log reports **SCM `smc arm 32`**, which
is distinct from the older legacy-buffer convention and does not by itself
prevent starting AArch64 CPUs. Missing PSCI is therefore a mainline integration
gap, not proof that replacing secure firmware is necessary.

#### Approaches and alternatives retained for later

| Approach | Why it is interesting | Remaining limits / current decision |
| --- | --- | --- |
| **Stay single-core** | Already demonstrated through R12; permits display, touch-input and networking work without CPU-start changes | **Current choice.** Not proof of satisfactory performance, battery life, cpufreq, idle or suspend |
| **Native Linux Qualcomm CPU startup** | Adapt vendor SCM/ACC/LDO/L2 startup and Linux's holding pen; no native PSCI or full second-stage bootloader required | Needs exact firmware ABI, AArch64 flags, CPU affinity, register resources, coherency and SPM behaviour. Not implemented or tested here |
| **Nexus-specific lk2nd plus spin-table** | The [newer core helper][peer-cpu-boot] can release CPUs into a reserved holding loop; [spin-table setup][peer-spin-table] publishes the Linux release protocol | Requires a bullhead port, correct boot/PMIC/USB support and dedicated safe memory. Spin-table is not PSCI and does not automatically provide CPU-off/hotplug/suspend |
| **Runtime qhyp PSCI shim** | The [loader][peer-qhyp-loader] and [PSCI implementation][peer-qhyp-psci] supply an HVC-based PSCI interface by modifying the existing Qualcomm hypervisor in RAM | **Interesting but deferred.** Firmware-specific addresses, mappings and instruction checks are not Nexus compatibility or safety proof. RAM-only modification is not automatically harmless |
| **Stock/vendor-kernel route** | Stock Android already runs six cores using its vendor interface | A fallback if SMP matters more than the modern kernel; it retains the old kernel/support/security limitations, not a completed modern Linux port |
| **Different firmware/boot chain** | A compatible firmware stack could theoretically expose native PSCI | No suitable, verified Nexus replacement identified. Lumia/G4/OnePlus firmware is not interchangeable; no firmware flashing proposed |

The shim is **not native vendor PSCI** and is not merely a DT change. It
installs an implementation into a particular runtime hypervisor layout and
changes its mappings/dispatch. The pinned OnePlus path may attempt it before
spin-table fallback. Source availability makes it worth following, but we have
not accessed protected firmware memory, patched that hypervisor or executed
lk2nd/shim binaries on the Nexus. Nor does a reported Lumia success establish
which firmware/helper was used or prove that CPU-off and suspend work here.

#### Source findings that must survive the pause

- The [Lineage snapshot][lineage-lk2nd-pin],
  `1d53b54c7a8c41f3a5d4b244f9738d954c0109a1`, lists LG G4 but its
  [CPU-boot selection rules][lineage-smp-rules] do not select MSM8994; the
  optional helper is omitted. Listed G4 support is **not ready-made SMP proof**.
  The newer OnePlus snapshot `6f61e0076304889551ba8daceb09cff6044a2385` does
  select its vendor-derived helper. Neither inspected device list has bullhead.
- G4 and Nexus can both report board ID **`0xb64,0`**. This does not make their
  boot images, PMIC configuration or reserved-memory maps interchangeable.
- Vendor Nexus CPU1's ACC description has **LDO `0xf9071000` first**, then
  **ACC `0xf909b000`**. The generic lk2nd reader takes the first resource;
  copying that node without translating the resources targets the wrong block.
- Our [kernel SCM code][nexus-scm-mc] already marshals the multi-cluster boot
  command, but its public cold-boot wrapper targets all affinities and passes
  only the cold-boot flag. The [ABI defines][nexus-scm-flags] separately include
  the AArch64 flag. A future CPU1 experiment needs explicit masks/flags and
  firmware status rather than blind reuse of the wrapper or its fallback.
- The newer helper can return early without a propagated failure; a failed
  secure read can become zero. L2 wake/PLL failures also need explicit handling.
  A CPU-on/helper success response is **not proof of CPU arrival**.
- Firmware-programmed SAW/SPM behaviour can collapse a core on WFI. Disabling
  Linux cpuidle alone is not proof that a newly started CPU stays alive.

If revisited, require either a reproducible **bullhead** result for the matching
firmware, or a source-reviewed adaptation with exact resources/ABI, dedicated
nonconflicting handoff memory, explicit errors and recovery evidence. Start
with **CPU1 in the existing A53 cluster**, restricting actual startup rather
than just Linux's maximum CPU count. Prove CPU-pinned computation/coherent
memory and retained USB/recovery; treat A57 startup, hotplug, cpufreq, CPU-off
and suspend as separate gates. No such boot is currently planned.

### Active approximately ten-boot unknown-clearing campaign

These are **custom test boots**, each separately approved and supervised;
stock recovery is an additional reboot. Source preparation, static checks and
builds happen **outside** this budget. No tests are authorized by this document.
Keep the known-good USB/log/recovery path and short windows, with stock battery/
temperature checks between attempts; no prolonged or unattended operation.

The owner initially selected eMMC, multicore and display investigations,
sharing already-qualified secondary tests where safe. **Nine campaign boots
have been used: R8, R10, R11, R12, R13, R14, R15, R16 and R17.** R9 was built but never booted. Basic
eMMC reads and touch-controller/function discovery are now measured; two
attempts exposed tooling assumptions rather than phone hardware blockers.

**Revised focus: single-core display/touch and other hardware topics.** The
previous multicore allocation is paused, not consumed. Approximately ten total
boots remains a review point rather than a hard limit; source review and
separate approval determine each actual test.

| Allocation | Question / stop criterion |
| --- | --- |
| **Display first** | Stage infrastructure/IOMMU, exact Nexus panel-power adaptation and changing CPU-rendered pixels on one core. Stop at unverified secure setup or unsafe bias assumptions; no GPU prerequisite |
| **Actual touch input** | Observe contact/release/coordinates after source/config review; distinguish controller discovery from working interaction and display integration |
| **Shared secondary tests / other topics** | Carry the verified protected eMMC/RMI query when it does not obscure the primary failure; investigate networking or another justified hardware gate as scope is selected |
| **Multicore / PSCI** | **Deferred.** Retain the approaches above for a future 2027 reassessment; no CPU-start, shim or secure-firmware experiment now |

**Optional follow-up only if useful evidence justifies more boots:**

| Allocation | Conditional question |
| --- | --- |
| **1-3: focused fixes/control** | Reconfirm a localized display/input failure with a new measurable hypothesis or retain a baseline. Do not spend boots on easy unrelated feature badges |
| **3: Wi-Fi** | PCIe0/link and device enumeration, appropriate Nexus firmware startup, then association/traffic or a focused blocker test. Use Nexus wiring/calibration, not OnePlus PCIe1/GPIOs |
| **2: display/touch integration** | Fresh power/init and actual interaction or targeted timing/reset fixes; no GPU dependency |
| **2: reserve** | Recovery/control or a fix with a new measurable hypothesis; no obligation to use the paused multicore allocation |

This now prioritizes **single-core display/touch/storage/network uncertainty**, not full
Lumia parity. A reproducible, localized failure is a useful outcome. Two
attempts at the same unresolved blocker without better evidence should trigger
a pause and source review. Audio, cameras, nanohub, GPU userspace, full charging
and suspend are deliberately outside this boot campaign; safe power remains a
separate prerequisite for long-running use.

## Four different software support stories

| Stack | What it provides | Limits |
| --- | --- | --- |
| Final Google Android 8.1 | Existing vendor 3.10 kernel, Android drivers/services, firmware and phone UI | Last official security patch is December 2018. "Final official" does not mean currently secure. |
| Unofficial LineageOS 22.2 / Android 15 | The [checked release][lineage-release] reports many functional phone features and selected kernel backports | Still vendor **3.10-based**, with old vendor blobs/firmware. Maintainer-reported tests are not local tests. The checked release runs 64-bit-only apps; that is a build choice, not this CPU's hardware limit. |
| Experimental native Linux | Existing mainline DT and a **6.16** kernel package for the MSM8992/MSM8994 family | Partial integration, not Android hardware support carried forward automatically; GUI, networking and safe autonomous charging not demonstrated here |
| Same-SoC community fork | Lumia 950/OnePlus 2 work plus our pinned **7.3-rc2-based** Nexus branch | Local bounded one-core/log/USB-shell milestone achieved; no full Nexus UI/network/power port. Android 17/Lumia release titles are not proof of complete Nexus support or stable upstream 7.3. |

[Official Lineage support][lineage-official] ended with historical releases;
the Android 15 build is a separate unofficial project. The Nexus 5X is not a
supported [GrapheneOS device][graphene]. Neither project is being installed or
fully evaluated by this hardware-documentation task.

A Linux chroot under Android would retain Android's kernel and device services.
That is different from booting a new kernel. A working Android VNC client is
also different from running a native mainline display/audio stack.

## What mainline actually contains

The **unmodified upstream** source baseline inspected here is Linux v7.4, commit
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

## Nexus versus Lumia 950: what the community fork changes

This comparison supersedes the earlier implication that we would need to
develop most of the missing SoC drivers ourselves. It does **not** supersede
the distinction between unmodified upstream support and unmerged community work.

The [msm8994-mainline group][community-group] maintains a OnePlus 2 kernel and
Android stack. The [Lumia 950 device port][talkman-device] uses the **same
MSM8992 and Adreno 418** as the Nexus, extending that related MSM8994 work.
Its maintainer reports Android running with display, GPU, networking, audio,
charging and other hardware since December 26, 2026. Downloadable releases
exist, but **those results have not been independently reproduced here**.
No Lumia image or firmware was installed, booted or downloaded for the Nexus.

Sources checked and pinned:

- Lumia kernel: **`0d7630265ee36b120c43c294e3f1492869a97c64`**, branch
  `lineage-24-talkman`, December 28, 2026. Its actual
  [Makefile][talkman-version] says **7.3.0-rc2**, despite shorter "Linux 7.3"
  descriptions in release material.
- Lumia Android device tree: **`ef808f6e943be566d9002bea97bd27a8d7478100`**.
- OnePlus kernel base checked: **`b5e4837044db69b14f4e6b25a7ed8d735f3e8945`**,
  December 22. Recent commits address MDP5 command-mode transfer completion,
  recovery and tear-check, not merely imported upstream history.
- Community/Lumia Mesa branch checked: **`73138a76a63b4b73fd787f43ce2bbb6dc1815a65`**.

The Nexus board DTSI in the pinned Lumia kernel is **byte-identical to the
checked upstream Nexus DTSI**. The project has not silently completed bullhead:
it adds shared SoC infrastructure and Lumia-specific board work.

| Area | Concrete reusable evidence in the fork | Nexus difference / remaining work |
| --- | --- | --- |
| Boot and CPU | Lumia has six-core operation reported, CPU clocks/voltage/interconnect code and a complete board configuration | The Lumia CPU path expects **PSCI**; the Nexus DT still removes it. [Vendor Nexus CPU operations][vendor-cpu] instead use `qcom,8994-arm-cortex-acc`, [SCM boot calls][vendor-scm] and SoC power sequencing. One-core bring-up may defer SMP, not fix firmware differences, cpufreq or suspend. |
| Boot chain and RAM | Lumia build config explicitly documents **lk2nd** loading and its own DT/image placement; firmware reservations and logs are described | Stock Nexus fastboot/boot-image handoff, the rev_1.0 versus 0xb64 discrepancy and its carveouts remain separate. Do not copy Lumia UEFI/modem/reserved-memory maps. |
| Observation | Fork `mmo_defconfig` enables **PSTORE_RAM, PSTORE_CONSOLE, PSTORE_PMSG and built-in USB configfs/ACM** | Our Nexus-specific RAM layout now produced custom logs recovered in stock without root. R7 also demonstrated USB data, but built-in functions alone had not been enough. |
| Display controller | [MDP5 source][fork-mdp] has an explicit `msm8992_config`, **34 shared-memory blocks**, matching the vendor SoC description, and its own hardware-revision entry | SoC-variant support no longer needs inventing from scratch. Enable/connect the Nexus display pipeline, validate bandwidth/interrupts and actual operation. |
| DSI / PLL / PHY | [Host config][fork-dsi] includes the MSM8992 addresses; [20nm PHY code][fork-phy] has an explicit 8992 variant with PLL support and matching register bases; [SoC DT][fork-soc] connects them | Adapt Nexus supplies, lane/clock/TE settings and single-link operation. Lumia's Samsung panel is **dual-DSI**; the Nexus preferred JDI setup uses DSI0 and disables DSI1. |
| Display memory translation | [IOMMU driver][fork-iommu] contains an actual `qcom,msm8992-mdp-iommu` match and variant-specific code, not just a DT label | Nexus firmware handoff, context/stream settings, memory reservations and power ordering must still be verified. Existence of Lumia-compatible code is not proof of identical secure-firmware behavior. |
| Panel / bias / touch | Fork has a [JD35695 command-mode panel driver][fork-jdi] from OnePlus 2, plus working RMI4-family references on Lumia | Useful adaptation base, **not an exact JD35695B/Nexus module driver**. Its commands, timings and power assumptions differ. Nexus still needs its DW8768 bias and rails/reset ordering, PMI8994 WLED and RMI4 address/config. No exact DW8768 driver found in the checked regulator directory. |
| GPU | Exact [A418 kernel entry][fork-a418]: chip ID, **512 KiB GMEM**, firmware names; shared SoC GPU/power/IOMMU work | Large improvement over the vanilla catalog. Exact complete userspace path remains unverified: the checked community Mesa device catalog still names 405/420/430, not an explicit 418 entry. Maintainer-reported graphics is not a locally reproduced stack; initial 2D bring-up need not depend on acceleration. |
| Wi-Fi / PCIe | Fork MSM8992 DT describes PCIe0 and PHY; Lumia uses QCA6174A with ath10k and documents power sequencing | Same chipset family and SoC host are valuable. Nexus vendor wiring/calibration must be used: both sources use PM8994 GPIO 9 for a WLAN rail, but the Nexus bootstrap is TLMM **1**, versus Lumia **112**, with other enable/reset details to translate. |
| USB-C / primary charging | Shared USB/PHY support and [PMI8994 charger code][fork-charger], including temperature-zone and battery-policy inputs | Nexus has **FUSB301**, not Lumia's **UC120** controller, plus SMB1358 parallel charging. Neither exact FUSB301 nor SMB1358 driver was found in the checked fork directories. Correct source/current/role and pack-specific policy remain safety gates. |
| Fuel gauge | Actual [PMI8994 fuel-gauge driver][fork-gauge] reads voltage/current/temperature/capacity and accepts profile/ID data; can retain the existing profile on some identification failures | Translate the Nexus **BL-T19 BYD/Tocad profiles, ID selection and thermal/current policy**. Do not copy Lumia's BVT5E 3,000 mAh profile. Retaining SRAM on a failure is not proof of correct calibration or charging safety. |
| Audio | Fork supplies **WCD9330** codec and MSM8994/Q6 machine/remote-processor work, not only a similar WCD9335 driver | Reuse is plausible but requires Nexus ADSP firmware/loading, reservations, codec/microphone/speaker routes and calibration. Lumia's external speaker-amplifier paths are not a Nexus sound card. |
| Sensors and cameras | Same-SoC CAMSS/VFE/video work and many driver families are present/reported | Lumia sensors are handled differently; it does not supply the Nexus STM32/nanohub integration. Lumia camera sensors/modules differ from IMX377/OV5693 and their power/calibration. Defer these unless needed. |
| Suspend / thermal / reliability | Substantial measured-fix claims and actual related power/thermal code; very recent releases | Not a mature, independently validated Nexus power stack. Lumia firmware/idle states and thermal thresholds cannot be copied as policy for this unit. |

### Revised judgement

**Before this discovery:** a minimal console experiment was plausible, but a
useful touch appliance appeared to require major new SoC-driver development.

**After inspecting the fork:** a targeted port is more credible. Several
specific missing implementations already exist, including the correct MDP/DSI
variant and same-PMIC charger/gauge. Work shifts toward **auditing and adapting
an existing stack**, adding Nexus board/module support and testing it. That is
still substantial work, especially for safe power and boot observation; no
time-to-success estimate or ready-made image is justified.

The original implementation gates were:

1. Select/audit a known community source baseline; reconcile the Nexus DT and
   stock boot chain. Preserve its reservations and leave unrelated remote
   processors/peripherals disabled until their configuration is justified.
2. Establish observable, bounded one-core initramfs boots, then actual USB
   transfers. Logging must use the Nexus layout, not Lumia's addresses.
3. Adapt the JDI panel family driver to the Nexus commands, rails/bias and
   backlight. First target **changing CPU-rendered DRM pixels**, then touch;
   GPU userspace is not a prerequisite.
4. Translate Wi-Fi power/reset/PCIe and use the correct device firmware and
   this board's data. Do not reuse another phone's calibration or identifiers.
5. Treat charger/gauge/CC/thermal adaptation as an independent validation
   project before prolonged or unattended Linux operation. Decide whether
   primary-only charging is viable through evidence, not by guessing that
   parallel charging can simply be omitted.
6. Only then add GPU, audio, sensors or camera functionality needed by the use
   case. Different firmware and board policy remain relevant even on the same SoC.

No phone operation was performed for the original source-only comparison.
The later [preserved checkpoint](#preserved-bring-up-checkpoint-what-worked-and-what-did-not)
records builds, separately approved temporary boots and actual Nexus evidence.
Its bounded boot/log/USB, basic eMMC-read and RMI-controller milestones are achieved; the remaining gates above
still require implementation. Source presence and Lumia claims are not a
review of driver safety, upstream merge or complete Nexus hardware support.

## Hardware and support matrix

The vendor references below use the pinned Android-derived kernel commit
`65a266ae3d341b04bcf70250c7fa1f28cf687425` (Lineage 15.1 branch snapshot,
December 2018). That is a useful source reference, not a claim that its build
is byte-identical to Google's installed kernel. This table retains the
**vanilla upstream baseline**, with newly checked community opportunities
explicitly marked as fork work; the comparison above provides the details.

| Component | Identification and vendor evidence | Mainline status / realistic work |
| --- | --- | --- |
| **CPU / SoC** | MSM8992, four A53 plus two A57; all six online live | Basic boot foundations exist. Resolve firmware-compatible secondary-core startup; separately validate frequency scaling, idle, watchdogs and thermals. |
| **RAM / reservations** | 2 GB nominal; stock memory total captured; shared firmware/modem/splash carveouts | Board DT has reservations and historical overlap fixes. Correct handoff and carveouts remain essential; do not make all physical RAM available. |
| **eMMC** | Native tests identify `016G72`, 15,758,000,128 bytes and 46 GPT partitions on this unit. | R12 verified kernel read-only protection and two stable aligned direct reads at the conservative 50 MHz limit. No filesystem/write, full-speed, throughput or endurance claim. |
| **USB data controller** | Vendor DWC3/PHY integration; stock ADB and bootloader USB; R7 short native USB shell | Nexus PHY/routing/reset/clocks now adapted; real 0525:a4a7/CDC-ACM and one bidirectional query verified. Long sessions, replug, throughput, power/role changes and suspend remain untested. |
| **USB-C connector / CC** | Vendor **FUSB301**, I2C 5:0021; same address enumerated live. Public manufacturer datasheet exists. | Exact upstream FUSB301 driver was not verified. CC role/current detection is separate from the DWC3 core; nearby FUSB302/303 names are not substitutes. |
| **USB OTG / power output** | Physical USB-C, vendor role/charger controls | Needs working host role, VBUS control, current limits and no backfeed. Host operation and simultaneous charging are different questions. Do not copy ambiguous wiki OTG badges. |
| **Main PMICs** | Qualcomm **PM8994 / PMI8994**, vendor DT and teardown | RPM/SPMI regulator infrastructure exists. Correct rails do not imply a functioning charger, fuel gauge or complete low-power implementation. |
| **Primary charger** | Live supply driver **`qpnp-smbcharger`**; vendor **PMI8994 charger** with board-specific temperature/current/battery policy | Vanilla `qcom_smbx` is not a PMI8994 match; the **community fork does have a PMI8994 charger driver**. Nexus CC, pack and thermal policy still require safety-critical adaptation/testing. |
| **Parallel charger** | Live `usb-parallel` uses **`smb135x-charger`**; vendor DT explicitly declares **SMB1358**, I2C 6:001c, also enumerated live | Must coordinate with primary charger and source limits. Similar SMB charger drivers do not establish register compatibility or policy. |
| **Fuel gauge / battery** | Live BMS driver **`qcom,qpnp-fg`**; BL-T19-family 2,700 mAh pack; status/voltage/temp/counter available through Android service | **Community PMI8994 gauge implementation exists**; use Nexus profiles/ID and validate units/policy. No safe unattended native-Linux charging or battery endurance demonstrated here. |
| **Display controller** | Qualcomm MDSS/MDP5-era DSI pipeline in vendor kernel | Vanilla board lacks complete display integration. **Fork adds explicit MSM8992 MDP5, DSI/PLL/PHY and IOMMU variant support**. This changes the task from inventing those blocks to adapting/validating them on Nexus. |
| **LCD / panel** | Vendor preferred **JDI JD35695B, 1080x1920, RGB888, 60 Hz, DSI command mode**; selected source includes reset/TE and initialization tables | **Fork OnePlus JD35695 driver is a related implementation**, not an exact module match. Port Nexus commands/timings/power; prove changing pixels, refresh and cold start rather than a retained splash. |
| **Panel bias / backlight** | Vendor **DW8768**, I2C 5:003e, external display bias; same address enumerated live. PMI8994 WLED settings. | Upstream WLED building blocks exist; no exact DW8768 upstream driver verified. Do not assign a similar TI regulator by function alone. Enabling backlight is not evidence that DSI scanout works. |
| **Touch** | Native RMI I2C discovery identifies **Synaptics PLG551**, firmware **2171758**, at the physical I2C2 controller/address 0x20. | Stock supplies/reset/IRQ adapted to `syna,rmi4-i2c`; F01/F12 bound and R12 identity/function query passed. Real contact/release/coordinates, gestures, wake and display integration remain untested; no firmware flashing. |
| **GPU** | Live **Adreno 418**, stock Qualcomm GLES 3.2 renderer | Vanilla catalogs lack explicit 418. **Community kernel adds exact A418/512 KiB entry and platform work**. Complete userspace remains unverified; the checked Mesa catalog still lacks explicit 418, so neither claim the fork cannot render nor promise acceleration here. |
| **Wi-Fi** | **QCA6174**, vendor/teardown; live PCIe endpoint enumerates, but vendor/device files were not readable | Upstream ath10k plus **fork MSM8992 PCIe/PHY** are useful foundations. Translate Nexus wiring/reset and firmware/board data, not Lumia GPIOs; no association/traffic test here. |
| **Bluetooth** | Vendor QCA6174-family path, UART and supplies/reset; controller revision not obtained | Upstream HCI/UART/QCA infrastructure may be reusable; exact revision, patch loading, wake handshakes and audio need verification. Wi-Fi identification does not settle BT revision. |
| **Audio** | **WCD9330/Tomtom**, SLIMbus, Q6/ADSP, board routing and speaker supplies | Vanilla WCD9335 is not a match; **fork WCD9330 and machine/Q6 code exist**. Nexus routing, firmware, reservations and calibration remain; code availability is not actual playback/recording. |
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
| Charger / PMIC / codec | Vendor source/DT, live driver names, and now **fork PMI8994 charger/gauge and WCD9330 implementations** | Verified full register manuals and safe Nexus adaptation. SMB1358 remains a distinct gap; available code has not been audited or validated on this unit. |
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

The [checkpoint above](#preserved-bring-up-checkpoint-what-worked-and-what-did-not)
achieved a verifiable one-core initramfs boot and short USB shell, not a desktop
installation. Preserve the same discipline for future experiments:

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
- Android's `dumpsys dropbox --print SYSTEM_LAST_KMSG` initially returned two
  existing records without root. It later recovered uniquely identified
  custom-kernel logs after R2-R7: **the cross-kernel observation path is now
  locally demonstrated** for these images and stock firmware.
- The packaged kernel's RAM/console pstore options are disabled. They would
  need suitable configuration and matching reserved-memory layout before relying
  on this method. Our separate diagnostic uses the RAM backend and matching
  Nexus layout; R2's unplanned init panic/recovery supplied actual evidence.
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
| Preserve a working stock baseline and inspect hardware | **Achieved.** Final firmware and inventory preserved; separately approved unlock/reset, temporary tests and return to stock unlocked/orange verified. |
| Android thin client / networked UI | **Most practical near-term route.** Existing Android hardware stack avoids porting display/audio/charging. Exact app and server interoperability still needs testing on this Nexus. |
| Newer Android / Linux userspace under Android | **Plausible separate project.** Unofficial Lineage exists; a chroot retains its vendor kernel and does not provide a mainline Linux upgrade. |
| Minimal native Linux kernel/initramfs experiment | **Achieved at bounded scope.** One CPU, native init, persistent logs and short USB shell verified; exact source/image/build checkpoint preserved. |
| Mainline-based 2D UI + touch | **More credible after the Lumia comparison.** Actual MSM8992 display/PHY code and a related JDI panel driver exist. Nexus panel power/commands, input and real refresh still require work. |
| Mainline-based networked touch appliance | **Worth a focused adaptation project, not demonstrated here.** PCIe and primary charger/gauge code reduce invention; Nexus CC/parallel-charger, pack/thermal and reliability validation remain substantial. |
| Voice satellite | **Better source foundation, still later-stage.** Actual WCD9330/Q6 code exists in the fork, but Nexus firmware/routing and recorded/playback tests remain. Android/server processing is still the fastest practical route. |
| Complete modern Linux smartphone | **Poor first target.** Cameras, telephony/GNSS, fingerprint and multimedia add large dependencies not needed for a terminal. |

### Physical limits and support promises to avoid

- **USB-C does not mean USB 3.0:** this phone's vendor configuration limits
  the data port to USB 2.0/high speed.
- There is no microSD slot or additional physical RAM to enable in a DTS.
- Upstream **Turnip does not support A4xx**. The community stack separately
  claims an experimental **fd4vk** implementation and enables it in Android
  build configuration. That is not upstream Turnip support, conformance or a
  verified Nexus graphics stack. Lack of Turnip alone is not proof that all
  possible hardware Vulkan implementations are physically impossible.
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

The discovered community fork is a concrete shared MSM8992/MSM8994 lead worth
evaluating now. Review the pinned implementation and exact Nexus blockers
rather than assuming either that the old package exhausts community progress
or that a fork's newer version and another board's success solve this phone.
The separate EVO 3D and TouchPad investigations are useful comparisons, not
compatibility proofs for this hardware.

## Source map and private evidence boundary

The owner archive contains the firmware/provenance, hardware inventory,
selected earlier revision/update/log-export records and the public source
snapshots used here. Raw logs, unique serials/MACs, calibration, account data,
biometrics and firmware binaries are **not published**.

Key starting points:

- [Preserved Nexus kernel branch][nexus-fork] and [pinned build/test/restart instructions][nexus-tools].
- [Linux board DT][board-mainline], [revision 1.0][rev10],
  [revision 1.01][rev101], [MSM8992][soc8992], [shared MSM8994][soc8994].
- [Vendor board][board-vendor], [display][display-vendor],
  [panel commands][panel-vendor], [touch][touch-vendor],
  [USB-C/fingerprint][misc-vendor], [power policy][power-vendor],
  [wireless/NFC][connectivity-vendor], [sensor hub][hub-vendor],
  [camera][camera-vendor] and [audio routing][audio-vendor].
- [Experimental package][kernel-package], [configuration][kernel-config],
  [device wiki][device-wiki], [SoC wiki][soc-wiki].
- [Same-SoC Lumia board][talkman-board], [shared SoC additions][fork-soc],
  [maintainer report][talkman-kernel-report] and the pinned
  [Lumia Android build assumptions][talkman-build].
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
[community-group]: https://github.com/msm8994-mainline
[talkman-device]: https://github.com/giannoccarol/android_device_msft_talkman_mainline/tree/ef808f6e943be566d9002bea97bd27a8d7478100
[talkman-version]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/Makefile
[talkman-kernel-report]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/.github/README.md
[talkman-board]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/arch/arm64/boot/dts/qcom/msm8992-msft-lumia-octagon-talkman.dts
[talkman-build]: https://github.com/giannoccarol/android_device_msft_talkman_mainline/blob/ef808f6e943be566d9002bea97bd27a8d7478100/BoardConfig.mk
[fork-soc]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/arch/arm64/boot/dts/qcom/msm8992.dtsi
[fork-mdp]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/gpu/drm/msm/disp/mdp5/mdp5_cfg.c
[fork-dsi]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/gpu/drm/msm/dsi/dsi_cfg.c
[fork-phy]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/gpu/drm/msm/dsi/phy/dsi_phy_20nm.c
[fork-iommu]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/iommu/arm/arm-smmu/qcom_iommu.c
[fork-jdi]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/gpu/drm/panel/panel-jdi-jd35695.c
[fork-a418]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/gpu/drm/msm/adreno/a4xx_catalog.c
[fork-charger]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/power/supply/qcom-smbchg.c
[fork-gauge]: https://github.com/giannoccarol/linux/blob/0d7630265ee36b120c43c294e3f1492869a97c64/drivers/power/supply/qcom-pmi8994-fg.c
[vendor-cpu]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/drivers/soc/qcom/cpu_ops.c
[vendor-scm]: https://github.com/LineageOS/android_kernel_lge_bullhead/blob/65a266ae3d341b04bcf70250c7fa1f28cf687425/drivers/soc/qcom/scm-boot.c
[nexus-fork]: https://github.com/rggammon/nexus5x-linux/tree/bullhead-bringup
[nexus-tools]: https://github.com/rggammon/nexus5x-linux/blob/9ebf03c75e4acfb8dac9bb239c4f4085290f2c26/tools/bullhead/README.md
[nexus-kernel-commit]: https://github.com/rggammon/nexus5x-linux/commit/fb9342a6093da17a97668cb0e7d0cd37ada99fc1
[nexus-tools-commit]: https://github.com/rggammon/nexus5x-linux/commit/3b0c3dbe6e0a1339a80c148b49fde879ea33fe5e
[nexus-discovery-commit]: https://github.com/rggammon/nexus5x-linux/commit/382cf9cf68c7978ccb0bdb492451985e407fbecd
[g4-mr]: https://gitlab.nura.eco/nura/pmaports/-/merge_requests/4344
[g4-wiki]: https://wiki.nura.eco/index.php?title=LG_G4_International_(lg-h815)&oldid=101134
[op2-wiki]: https://wiki.nura.eco/wiki/OnePlus_Two_(oneplus-oneplus2)
[op2-kernel-pin]: https://github.com/msm8994-mainline/linux/tree/b5e4837044db69b14f4e6b25a7ed8d735f3e8945
[op2-device-pin]: https://github.com/msm8994-mainline/android_device_oneplus_oneplus2_mainline/tree/5685d6f08192f183befc098ea500840fe158c0b3
[peer-lk2nd-pin]: https://github.com/msm8994-mainline/android_external_lk2nd/tree/6f61e0076304889551ba8daceb09cff6044a2385
[g4-peer-dt]: https://github.com/msm8994-mainline/linux/blob/b5e4837044db69b14f4e6b25a7ed8d735f3e8945/arch/arm64/boot/dts/qcom/msm8992-lg-h815.dts
[op2-peer-dt]: https://github.com/msm8994-mainline/linux/blob/b5e4837044db69b14f4e6b25a7ed8d735f3e8945/arch/arm64/boot/dts/qcom/msm8994-oneplus-oneplus2.dts
[op2-panel-pin]: https://github.com/msm8994-mainline/linux/blob/b5e4837044db69b14f4e6b25a7ed8d735f3e8945/drivers/gpu/drm/panel/panel-jdi-jd35695.c
[peer-cpu-boot]: https://github.com/msm8994-mainline/android_external_lk2nd/blob/6f61e0076304889551ba8daceb09cff6044a2385/lk2nd/smp/gpl/msm8994.c
[peer-spin-table]: https://github.com/msm8994-mainline/android_external_lk2nd/blob/6f61e0076304889551ba8daceb09cff6044a2385/lk2nd/smp/spin-table/spin-table.c
[peer-devices]: https://github.com/msm8994-mainline/android_external_lk2nd/blob/6f61e0076304889551ba8daceb09cff6044a2385/Documentation/devices.md
[peer-qhyp-loader]: https://github.com/msm8994-mainline/android_external_lk2nd/blob/6f61e0076304889551ba8daceb09cff6044a2385/lk2nd/smp/gpl/qhyp-psci/load.c
[peer-qhyp-psci]: https://github.com/msm8994-mainline/android_external_lk2nd/blob/6f61e0076304889551ba8daceb09cff6044a2385/lk2nd/smp/gpl/qhyp-psci/psci.c
[lineage-lk2nd-pin]: https://github.com/LineageOS/android_external_lk2nd/tree/1d53b54c7a8c41f3a5d4b244f9738d954c0109a1
[lineage-smp-rules]: https://github.com/LineageOS/android_external_lk2nd/blob/1d53b54c7a8c41f3a5d4b244f9738d954c0109a1/lk2nd/smp/rules.mk
[nexus-scm-mc]: https://github.com/rggammon/nexus5x-linux/blob/382cf9cf68c7978ccb0bdb492451985e407fbecd/drivers/firmware/qcom/qcom_scm.c#L426
[nexus-scm-flags]: https://github.com/rggammon/nexus5x-linux/blob/382cf9cf68c7978ccb0bdb492451985e407fbecd/drivers/firmware/qcom/qcom_scm.h#L97
