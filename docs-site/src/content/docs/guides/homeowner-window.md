---
title: "Homeowner draft: widen a window opening"
description: For homeowners and DIY builders, no programming. Turn your measurements into a draft set of plans to take to a licensed engineer, step by step, using the window example.
---

This page is for homeowners and DIY builders. You do not need to know how to program. You will use an AI assistant,
such as Claude or ChatGPT, and the files you already have: your measurements, your notes and a quote.

The example here is a real kind of job: **widening two window openings and adding one new window in a concrete block
house.** You can follow it with the sample files below, then do the same for your own house.

:::caution[A draft, not engineered plans]
What you make here is a **homeowner draft**. It is not engineered and it is not for a permit. You take it to a
licensed engineer, who completes everything shown in red, checks the rest and seals the set. Read
[Drafter, not engineer](/concepts/drafter-not-engineer/) for why.
:::

## 1. See what you will end up with

Here is the finished example: three sheets with the plan, the window elevations, the details, the wind pressures and
a list of open items for the engineer.

[![The floor plan, elevations and window details of the example](/ref/examples/window-opening/preview-plan-elevations.png)](/examples/window-opening/)

[Open the example set](/examples/window-opening/set/) in your browser, or [download the PDF](/examples/window-opening/sheet-set.pdf).

Everything in **red** is something the engineer decides or confirms. Everything else came from the homeowner's
measurements and notes.

## 2. Gather your files

You need three things. Here are the sample versions from the example, so you can see what each one looks like:

| What | Sample from the example |
|---|---|
| A sketch of your house with measurements (a photo of a hand sketch is fine) | [01 my-house-sketch.pdf](/ref/examples/window-opening/sample-homeowner-files/01%20my-house-sketch.pdf) |
| The quote for your new windows | [02 window-quote.pdf](/ref/examples/window-opening/sample-homeowner-files/02%20window-quote.pdf) |
| Your notes: what you want to change, in plain words | [03 what-i-want.txt](/ref/examples/window-opening/sample-homeowner-files/03%20what-i-want.txt) |

The samples are made up: there is no real house, owner or address in them. To try the whole thing before using your
own house, download these three and use them.

## 3. Look up your wind speed

Plans in hurricane country need a wind speed for your address. Look it up on the
[ASCE Hazard Tool](https://ascehazardtool.org): enter your address, choose **ASCE/SEI 7-22** and **Risk Category
II**, and write down the wind speed in mph. The example uses 141 mph.

You will also be asked for an **exposure**, B, C or D, which depends on what surrounds your house. If you are not
sure, say so: the draft marks it red and the engineer decides.

## 4. Open the window starter

[Open the window starter in your browser](/ref/examples/window-opening/starter.html).
Select **Try example** to see all three sheets. The practice data is fictional. Clear it before
using your measurements. No installation or GitHub account is needed.

The starter supports one to three new openings or widenings in a one-story, 8-inch block house.
The existing head and sill stay in place for a widening. Ask for a custom drawing if your project
differs. Use a survey for lot geometry. Separate wall fragments appear when a rectangular footprint
is not confirmed.

## 5. Use ChatGPT to read your documents

1. Select **Copy prompt** in the starter. Paste it in ChatGPT or another assistant with your
   sketch, notes and quote. Share only what you intend to give that service.
2. Check the assistant's table. Verify which sizes refer to the masonry and which refer to the
   units. Confirm left and right as viewed from outside. Leave unknown measurements blank.
3. After you confirm the table, copy the entire JSON block, including the opening and closing
   braces. It is a short list of your measurements in a format the drawing tool can read.
4. Return to the starter, paste the block and select **Draw three sheets**. If you see a
   measurement error, give the message to the assistant and check the corrected values.

The drawing step runs in your browser. The browser uses the same template whichever assistant
read the measurements. The wind kit leaves pressures open when required information is missing.

## 6. Check each sheet and save the draft

Check the schedule on S0.0, the elevations and locations on A1.0 and the review details on S1.0.
A clean layout check only covers presentation. To make a change, revise the measurements and
draw again. Save the measurements for your next session.

Choose **Save HTML**. Open the saved file in your browser and use **Print / Save as PDF** at
100% on 36 × 24 inch paper. If you left the address out of chat, use **Edit** to add it and
download the edited HTML before printing.

For assistants with code tools, see the [repository instructions](/ref/examples/window-opening/STARTER_PROMPT.md).

## 7. Take the draft to a licensed engineer

Bring the PDF, your sketch and your quote. The list of **open items** on the first sheet tells the engineer exactly
what is still theirs to decide: the wind values, the structure over and beside each new opening, the reinforcing, and
the window product approvals. Once the engineer has completed those, checked the set and sealed it, it can go to the
building department.

---

**Next:** look through the other [examples](/examples/), or read [what Oasis-Blueprints is](/get-started/what-it-is/).
