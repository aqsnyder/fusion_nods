/* For all three programs: the loader at the beginning of the flash, and the goggle's own for each of its two places. build.py says where, with
 * FROM, ROOM, RAM_FROM and RAM_ROOM. The loader keeps away from the first half of the RAM, so that what a crashed program has left there can still be
 * read. The stack lies at the very bottom of the RAM: one that grows too long faults instead of eating variables */
MEMORY {
  program (rx) : ORIGIN = FROM, LENGTH = ROOM
  ram (rwx)    : ORIGIN = RAM_FROM, LENGTH = RAM_ROOM
}
STACK = 8K;

SECTIONS {
  .vectors : { program_begin = .; KEEP(*(.vectors)) } > program
  .about FROM + 0x200 : { KEEP(*(.about)) } > program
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
