# TMDS62LEVM source and calibration

The board in the photo is marked AM62L EVM PROC181E1-1. The bundled 2000 × 1125 transparent PNG is the original Texas Instruments gallery image. Keep its full canvas when using these coordinates. The cable art, captions and LED overlays are TOBI illustrations. The running-board reference used to confirm the heartbeat is not needed to reproduce the examples. [TI board and gallery](https://www.ti.com/tool/TMDS62LEVM) · [original TI photograph](https://dam.ti.com/transform/e6d86f14-3a70-4db3-b1c6-157a132aa19c/TMDS62LEVM) · [upstream TOBI artwork](https://github.com/TexasInstruments/TOBI/tree/master/docs/artwork)

| Element | Native photo pixels (x, y) | Evidence |
| --- | --- | --- |
| HDMI J13 | 530, 564 | Left-side HDMI Type-A mouth |
| USB keyboard J15 | 1504, 665 | Right-side USB-A host port below MicroSD |
| USB serial J7 | 534, 260 | Upper Micro-B port marked UART, first FTDI channel |
| Ethernet J9 | 1535, 359 | Lower RJ45 on the right |
| USB-C power J17 | 534, 826 | Upper USB-C socket marked Type-C PWR |
| LD8 | 554, 876 | J17 input voltage |
| LD5 | 642, 778 | Successful J17 power negotiation |
| LD6 | 1079, 849 | Board power good |
| LD9 | 1095, 907 | SoC GPIO0_123, Linux green heartbeat |

The designators follow the PROC181E1-1a schematic, sheets 12, 34 and 44, the assembly files and the physical silkscreen. These resolve differences in the user guide’s USB numbering and user-LED table. Figure 2-1 gives the general board layout. The test image enables the Linux heartbeat trigger on GPIO0_123, and a powered-board field reference confirmed the LD9 location beside steady LD6. The example powers J17. J19 uses a different input/negotiation pair, LD11 and LD10. [TI design package, schematic and BOM (ZIP)](https://www.ti.com/lit/zip/SPRCAL6) · [TI EVM user guide](https://www.ti.com/lit/ug/sprujg8b/sprujg8b.pdf) · [TI Linux device tree](https://github.com/TexasInstruments/ti-linux-kernel/blob/ti-linux-6.18.y/arch/arm64/boot/dts/ti/k3-am62l3-evm.dts#L85-L95) · [serial host setup](https://dev.ti.com/tirex/content/tirex-product-tree/processors-devtools/am62lx_evm_quick_start_guide.html)

In the LED troubleshooting scene the plug seats at 2.64 s. In its upper close-up LD8 is centered near output pixel (662, 207) and LD5 near (750, 109). In the board-status close-up LD6 is near (630, 347) and LD9 near (652, 427). Compare the exported GIF at 2.64, 2.80 and 3.80 s. Compare 6.70 s with 7.48 s for the heartbeat. Average a small patch around each lamp when measuring the glow, since a hot center can be nearly white. The final poster captures an illuminated heartbeat phase.

The editable illustration sources were imported from Texas Instruments TOBI with its [upstream license](TOBI-LICENSE). Photography is credited to Texas Instruments.
