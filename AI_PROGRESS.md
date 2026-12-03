# Experiments
- Baseline and integrated-disabled: module_layout 0x7b99c8ef.
- KSU kprobes: 0x249d3753.
- Manual hook: missing hooks.
- Syscall hook: conflicting nofault macro; fix committed in 31cfe304cadc58a7e18c454aaa3beec66f812fe5.
- Full original Himax CRC manifests and Android runtime verification pending.
- Run 68 (47150937848): syscall hook enabled, KPROBES and KPROBE_EVENTS disabled. Both Himax modules built; module_layout stayed at 0x249d3753 instead of 0x7b99c8ef. This rules out the probe options as a sufficient fix. Compare the genksyms inputs for matching baseline and KernelSU-enabled builds before another ABI change.
