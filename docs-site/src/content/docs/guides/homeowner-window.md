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

## 4. Add Oasis-Blueprints to your assistant

Oasis-Blueprints is a free add-on, called a skill, that teaches the assistant how to draw plan sheets.

1. Download `oasis-blueprints.zip` from the
   [latest release](https://github.com/oasiseng/Oasis-Blueprints/releases/latest). It is a single file; you do not
   need to open it.
2. Upload it where your assistant manages skills.

The [install page](/get-started/install/#as-a-skill-in-claude-or-chatgpt) has the details for each assistant.

## 5. Paste the starter prompt

Open a new chat, attach your three files, and paste the text below. Fill in the parts in `<angle brackets>`: what you
want to change, your wind speed and your exposure.

```text
I am a homeowner, not an engineer. I want to prepare a draft set of plans that I can take to a
local engineer.

Use the Oasis Blueprints sheet framework: https://github.com/oasiseng/Oasis-Blueprints
Start from its example "examples/window-opening" (a homeowner draft for widening window openings
in a concrete block house) and follow that example's README.

My project: <one or two sentences: which openings, how wide now, how wide I want them>.
Attached: my sketch with measurements, my notes, and the window quote.

Rules for this draft:
1. Draw only what I measured or told you. Do not invent dimensions. Ask me for any that are missing.
2. Do not choose any structural size or product (rebar, embedment, grout, epoxy, lintel). Show the
   detail from the framework's library and mark those items in red as "by the engineer".
3. Wind: use V = <___> mph, from the ASCE Hazard Tool (ASCE/SEI 7-22, Risk Category II), and
   Exposure <___>. Run the framework's wind kit for the pressure table and mark it
   "engineer to confirm".
4. List every red item as an open item on the first sheet.
5. Title block: my address, and "Homeowner draft: not engineered, not for permit". No engineer's
   name and no seal.
6. Give me the set as HTML and PDF. Then show me each sheet and ask me what to fix.
```

The same text is in [STARTER_PROMPT.md](/ref/examples/window-opening/STARTER_PROMPT.md) if you prefer to download it.

## 6. Answer the questions and check each sheet

The assistant will ask for any measurement it is missing. It does not guess them, so answer with what you measured.

When it shows you the sheets, check them against your house: the room names, the wall each window is on, the widths
and heights. Ask for changes in plain words, for example "the kitchen window is on the back wall, not the side".

## 7. Take the draft to a licensed engineer

Bring the PDF, your sketch and your quote. The list of **open items** on the first sheet tells the engineer exactly
what is still theirs to decide: the wind values, the structure over and beside each new opening, the reinforcing, and
the window product approvals. Once the engineer has completed those, checked the set and sealed it, it can go to the
building department.

---

**Next:** look through the other [examples](/examples/), or read [what Oasis-Blueprints is](/get-started/what-it-is/).
