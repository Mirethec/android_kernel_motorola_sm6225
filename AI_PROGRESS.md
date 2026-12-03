# Experiments
- Baseline and integrated-disabled: module_layout 0x7b99c8ef.
- KSU kprobes: 0x249d3753.
- Manual hook: missing hooks.
- Syscall hook: conflicting nofault macro; fix committed in 31cfe304cadc58a7e18c454aaa3beec66f812fe5.
- Full original Himax CRC manifests and Android runtime verification pending.
- Run 68 (47150937848): syscall hook enabled, KPROBES and KPROBE_EVENTS disabled. Both Himax modules built; module_layout stayed at 0x249d3753 instead of 0x7b99c8ef. This rules out the probe options as a sufficient fix. Compare the genksyms inputs for matching baseline and KernelSU-enabled builds before another ABI change.
- Run 69 (47155959261): the KSU-disabled and syscall-hook configurations had byte-identical sorted kernel/module.symtypes; the config diff contained only KernelSU settings. The syscall-hook build still produced 0x249d3753. The diagnostic did not build a complete baseline or measure its final CRC in this run. Compare the CRC emitted into kernel/module.o and the final Module.symvers for both configurations in the same runner before changing the workflow again.
- Run 70 (47163056146): on the same runner, both the KernelSU-disabled baseline and syscall-hook builds emitted 0x249d3753 in kernel/module.o.symversions and retained it in final Module.symvers. This moves the investigation to reproduction of the original ROM build inputs. Current Clang package 15682573 differs from the ROM package 15071444 despite advertising the same LLVM revision. Recover the exact package and compare against a previously passing baseline before attributing the drift to Clang.
