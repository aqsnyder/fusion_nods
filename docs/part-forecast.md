---
title: Part forecast
nav_order: 15.5
---

# Part forecast

Can every part still be bought, and for how long? Nothing that its maker has ended goes into the goggle (D-62). Aaron, 2026-12-23:
"I would rather not order something that is discontinued. we should be mindful of or component forecasting."

All 149 part numbers on the boards were read on 2026-12-23, those that came later when they came, for the quantities of one goggle and the bench adapter: at DigiKey, and most
capacitors at LCSC. Stock, price, lead time and state of each one are in
[`order/parts.csv`](https://github.com/aqsnyder/fusion_nods/blob/main/order/parts.csv). Nothing was ordered. The screen adapter for the bench, drawn the day after, needs no other part numbers.

| On that day | Part numbers |
|---|---|
| Made, and on the shelf | 128 |
| Made, not on the shelf that was read, but there is a way round it | 21 |
| Called obsolete by one shop, not by its maker: the screen's connector | 1 |
| Discontinued, or its maker names an end | 0 |

## Swapped on 2026-12-23

The first reading found four discontinued parts, two that were ending and several too weak for the cold or the heat. The boards now carry the
parts on the right. Except for the battery connector and the shunt they sit on the same pads. Most of the new capacitors also stand 105 or
125 °C where the old ones stand 85 °C, which boards A and D need in hot weather. Every board went through all its checks again.

| Part before | Why it went | On the boards now | On the shelf (2026-12-23) |
|---|---|---|---|
| Murata GRM155R61A105KE15D, 1 µF 0402 | **Discontinued** | [GRM155Z71A105KE01D](https://www.lcsc.com/product-detail/C528974.html), X7R | 25,580 at LCSC |
| Murata GRM188R61A475KE15D, 4.7 µF 0603 | **Discontinued** | [GRM188Z71A475KE15D](https://www.lcsc.com/product-detail/C913474.html), X7R | 41,565 at LCSC |
| Murata GRM188R71E105KA12D, 1 µF 25 V 0603 | **Discontinued** | [KEMET C0603C105K3RACTU](https://www.digikey.com/en/products/detail/kemet/C0603C105K3RACTU/3317410), X7R | 674,543 at DigiKey |
| Murata GRM31CR61E226KE15L, 22 µF 25 V 1206 | **Discontinued** | [GRM21BC81C226ME44L](https://www.lcsc.com/product-detail/C258782.html), 16 V, X6S, 0805: shorter, for a fall (D-117), and more of them | 70,260 at LCSC |
| ams OSRAM SFH 4715B, order code Q65113A9877 | **Last orders on 15 April 2027** | [The same light under code Q65115A4813](https://ams-osram.com/products/leds/ir-leds/osram-oslon-black-sfh-4715b), in full production | Not found at a shop yet; 3,438 of the old code |
| Murata NCP15XH103F03RC, thermistor | Not for new designs | [NCU15XH103F60RC](https://www.digikey.com/en/products/detail/murata-electronics/NCU15XH103F60RC/9686714), its follow-up | 33,727 at DigiKey |
| Stackpole CSS1206FT3L00, 3 mΩ | None before June 2027 | [Vishay WSLP12063L000FEA](https://www.digikey.com/en/products/detail/vishay-dale/WSLP12063L000FEA/9758363) | 11,985 at DigiKey |
| Molex 78171-0006 | No shop has it | [78171-5006](https://www.mouser.com/ProductDetail/Molex/78171-5006?qs=rg3U/5nEhHebybovUSxaJg%3D%3D) | 34,576 at DigiKey |
| JST SM06B-GHS-TB on board E, made for −25 °C and up | Too narrow for the cold | The same 78171-5006, −40 to 105 °C | |
| Efinix TI180J484C4, made for 0 °C and up | Too narrow for the cold | [TI180J484I3](https://www.digikey.com/en/products/detail/efinix-inc/TI180J484I3/21263490), −40 to 100 °C. Its memory runs at 2.5 instead of 3.0 Gbit/s, the picture links stay | 252 at DigiKey |
| ECS ECS-2520MV-250-BN-TR, 25 MHz clock | Not for its state: the cameras' timing needs 27 MHz (D-74) | [Epson SG-210STF 27.0000ML3](https://www.digikey.com/en/products/detail/epson/SG-210STF-27-0000ML3/4437338) | 6,100 at DigiKey |
| Six Murata capacitors, and others made for 85 °C | No stock before 2027, or too little room for heat | The X6S or X7R version of each one | 8,000 to 5,700,000 |

## What will hold up the boards

Read again on 2026-12-24, because the program for the microcontroller is written now and says which chips it can run on. The small STM32G431CBU6, of
which LCSC has [4,898](https://www.lcsc.com/product-detail/C529356.html), is out: it has 32 KB of memory, and the program takes 39.

| Part | State | Way round it |
|---|---|---|
| Converter modules, seven TI TPSM82903 | DigiKey has none and expects 842 on 6 May 2027; lead time 26 weeks. [LCSC has 329](https://www.lcsc.com/product-detail/C6290583.html), but at $44 each, twelve times DigiKey's price | Six of the seven supplies need 2 A at most, so the [TPSM82902](https://www.digikey.ca/en/products/detail/texas-instruments/TPSM82902SISR/17394943) fits there, pad for pad: 355 expected on 4 March 2027. Only the FPGA's core supply needs the 3 A part |
| Microcontroller ST STM32G474CEU6 | None anywhere, 52 weeks. All of ST's G4 family [is short through 2027](https://www.773grp.com/blogs/news/stm32-shortage-2026-lead-times-by-family), but ST [makes it until January 2036](https://www.st.com/en/microcontrollers-microprocessors/stm32g474ce.html) | **Its twin, the STM32G473CEU6: [1,508 at LCSC](https://www.lcsc.com/product-detail/C1342773.html), from $6.38.** It is [the same chip without one timer](https://community.st.com/stm32-mcus-embedded-software-32/the-software-project-about-stm32g473cbt6-and-stm32g474cbt6-166921), which the goggle doesn't use. ST's register files of the two differ in nothing else, so the [firmware](firmware.md) needs no change for it |
| Memory, ISSI IS43LQ32256B | 74 at DigiKey, 136 at Mouser, then 99 weeks | Buy it early |
| FPGA, Efinix Ti180 | 252 of the wide temperature grade, then 75 weeks | Its sister, the Topaz Tz170: [90 at DigiKey](https://www.digikey.com/en/products/detail/efinix-inc/TZ170J484I3/26079992), then 71 weeks. [It fits the same pads](#a-second-fpga-for-the-same-pads) |
| The FPGA's [development kit](https://www.digikey.com/en/products/detail/efinix-inc/TI180J484C-DK/20524929), TI180J484C-DK | 31 at DigiKey on 28 September 2026, 10 on 14 December, 6 on 24 December, then 75 weeks | The sister's kit: [22 at DigiKey](https://www.digikey.com/en/products/detail/efinix-inc/TZ170J484C-DK/25973135), about $400 |

**The FPGA's package gets another base material,** as nearly all of Efinix's do, because the old one runs short ([notice](https://www.efinixinc.com/support/docsdl.php?s=ef&pn=PCN-2605-001) of 18 December 2026). Ours follows
once it is tested; the report is due by the end of July 2027. Size, connections and function stay the same.

### A second FPGA for the same pads

Efinix makes two families out of the same building blocks: Titanium, to which the Ti180 belongs, and the cheaper Topaz. From Efinix's own
papers, compared ball by ball on 2026-12-24:

| | Ti180, as drawn | Topaz Tz170 |
|---|---|---|
| Type for the goggle | TI180J484I3, $130 | TZ170J484I3, *about $110* |
| Package | 18 x 18 mm, 484 balls ([list](https://www.efinixinc.com/docs/ti180_pinout-v2.6.xlsx)) | The same, and all 484 balls have the same names ([list](https://www.efinixinc.com/docs/tz170_pinout-v0.3.xlsx)) |
| Supplies | 0.95, 0.85, 1.1, 1.8 and 3.3 V | The same, switched on in the same order ([data sheet](https://www.efinixinc.com/docs/topaz170-ds-v1.5.pdf)) |
| Temperature of the die | -40 to 100 °C | The same |
| Links to cameras and screens | Four in, four out, up to 2.5 Gbit/s a lane | Four in, four out, up to 2.0. The cameras need 1.8, the screens *0.8* plus pauses |
| Memory chip | 2.5 Gbit/s a pin | 2.4. Noise reduction needs an eighth of that |
| What both eyes take of its logic, memory blocks and multipliers | 66, 80 and 53 % | 66, 94 and 63 %, by [the same count](https://github.com/aqsnyder/fusion_nods/blob/main/gateware/docs/size.json) |

So board A can carry either of them without a change. The weak point is the memory blocks: with 94 % of them taken, place and route may not
find a way, and only Efinix's own program can tell (Q-15). One eye on the bench takes about half.

The two development kits are the same board with the same connectors, pin for pin ([Ti180](https://www.efinixinc.com/docs/ti180j484-devkit-ug-v1.5.pdf),
[Tz170](https://www.efinixinc.com/docs/tz170j484-devkit-ug-v1.1.pdf)), so board C and the screen adapter plug in the same way. The small one comes without Efinix's
plug-in cards, and [the bench](bench.md#what-plugs-in-where) needs four of them: the FMC-to-QSE card, [*about $96*](https://www.digikey.com/en/products/detail/efinix-inc/EFX-GPIO-FL-DC-C/25318112) by itself,
two camera cards, and the one that brings out wires. Those three were found only in the big kit, so we would make a small board in their place.

## Only one maker

If one of these ends, the goggle has to change. None has ended, as far as could be read on 2026-12-23.

| Part | Maker | What was found |
|---|---|---|
| Thermal core, Boson+ 640 | Teledyne FLIR | A current product, and not on FLIR's [list of old ones](https://oem.flir.com/categories/oem-legacy-products/) |
| Screen, 1.03" 2560 x 2560 | SeeYA | [In stock at $399](https://www.displaymodule.com/products/1-03-inch-micro-oled-display-2560x2560-with-mipi). SeeYA is [building a second factory line](https://www.oled-info.com/seeya-clears-its-last-ipo-hurdle-now-ready-go-public-soon) |
| The screen's connector, JAE FF0881SA1 | JAE | DigiKey calls it obsolete, but it is on none of JAE's lists of ended parts ([latest](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6537/MB-472.pdf)), Mouser had 2,897, and JAE's factory takes orders. Buy it together with the screens |
| Image sensor, Sony IMX585AAMJ1-C | Sony | [Active and in stock at RESTAR FRAMOS](https://www.restarframos.com/amer-en/product/image-sensors-and-vision-components/image-sensors/sony-starvis-2-imx585aamj1-c/) |
| Pod cable, 82287-100B-02-D | I-PEX | Active, [780 at DigiKey](https://www.digikey.ca/en/products/detail/i-pex/82287-100B-02-D/26975535), 8 weeks |
| Battery cells, INR21700-P50B | Molicel | Sold by [many shops](https://www.18650batterystore.com/products/molicel-21700-p50b-5000mah-50a-battery). Other 21700 cells fit the same case |

{: .guess }
Stock changes by the day. Each new capacitor has the size of the old one and the same or a higher rated voltage, so it should keep about as much
of its value at its working voltage. The makers' curves were not read one by one.

## How to read it again

1. Upload `order/upload.csv` as a list in a distributor's account and read stock, state and lead time of every line.
2. For a part without stock, ask [OEMsTrade](https://www.oemstrade.com) for the other shops and LCSC for its product cycle. A shop's word
   "obsolete" is not enough: look for the maker's own notice.
3. Put the result into `order/catalog.json` with the date, run `kicad-order-sheet`, and correct the tables above.

Read it again before every revision of a board and before any order.
