+++
title = "Parts of the goggle"
lead = "Every part number in the CAD model, with a place to buy it or someone who can make it. Prices were seen on the seller's page in December 2026 and January 2027."
reads = []
own_numbers = ["2026", "2027"]
+++
## Parts to make

{{ parts_list(True) }}

## Boards, cables and bought parts

{{ parts_list(False) }}

## Programme parts and what they cost

{{ table(["Stage", "Item", "Qty", "Low", "High", "Checked", "Notes"], programme_rows(), "tight dated") }}
