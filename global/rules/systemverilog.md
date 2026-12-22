---
paths:
  - "**/*.{sv,svh,v,vh}"
---

# SystemVerilog

- Follow the project's names. Otherwise ports end in `_i` and `_o`, active-low signals in `_n`, clock is `clk_i`, reset is `rst_ni`, registers are `_q` with next value `_d`.
- One module per file, with the same name. Add new files to the project's `.f` source list.
- Lint with Verilator `-Wall` and Verible. Waive one line with a reason, never a whole file.
- Testbenches check themselves and exit nonzero on failure.
- Quote timing, area, or frequency only from a tool run.
