/* Two banks of flash: the program in the first, the calibration and the wearer's settings in the second, so that the program goes on while a
 * setting is written. The stack lies at the very bottom of the RAM: one that grows too long faults instead of eating variables */
MEMORY {
  program (rx) : ORIGIN = 0x08000000, LENGTH = 256K
  ram (rwx)    : ORIGIN = 0x20000000, LENGTH = 128K
}
STACK = 8K;

SECTIONS {
  .vectors : { KEEP(*(.vectors)) } > program
  .about 0x08000200 : { KEEP(*(.about)) } > program
  .text : { *(.text*) *(.rodata*) . = ALIGN(8); } > program
  .ARM.exidx : { *(.ARM.exidx*) } > program
  .stack (NOLOAD) : { . += STACK; stack_top = .; } > ram
  .noinit (NOLOAD) : { *(.noinit*) . = ALIGN(8); } > ram
  .data : { data_begin = .; *(.data*) . = ALIGN(8); data_end = .; } > ram AT > program
  data_from = LOADADDR(.data);
  .bss (NOLOAD) : { bss_begin = .; *(.bss*) *(COMMON) . = ALIGN(8); bss_end = .; } > ram
  program_end = LOADADDR(.data) + SIZEOF(.data);
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
