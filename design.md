# Food Loop: Design Guide

This document describes the visual design of Food Loop: the colour palette, how each colour is used, the accessibility (contrast) results, and the specification of the screens designed so far.

> **Status:** based on the mobile mockups for screens 5 to 7 (Upload documents, Waiting for approval, Profile). All names, numbers and food-business details shown in the mockups are sample data.

---

## 1. Colour palette

Food Loop uses six colours. Do not add new colours without checking contrast first (see section 2).

| Name | Hex | Role | Used for |
|------|-----|------|----------|
| **Forest** | `#0A3D12` | Primary dark | Buttons, headers |
| **Leaf** | `#2E7D0A` | Primary mid | Links, focus rings, "done" state |
| **Orange** | `#F58A07` | Accent | Accent, "pending" state |
| **Mint** | `#EAF5E3` | Tint | Tints, chips, soft backgrounds |
| **Ink** | `#10200F` | Text | Body text and headings on light backgrounds |
| **Chili** | `#C8372D` | Danger | Errors, log out |

Page background in the mockups is a near-white green tint; cards are white.

### CSS variables

```css
:root {
  --forest: #0A3D12;
  --leaf:   #2E7D0A;
  --orange: #F58A07;
  --mint:   #EAF5E3;
  --ink:    #10200F;
  --chili:  #C8372D;
  --white:  #FFFFFF;
}
```

---

## 2. Contrast (WCAG 2.1 AA)

AA requires a contrast ratio of at least **4.5:1** for normal text and **3:1** for large text (18px bold or 24px regular and above) and for UI components such as borders and icons.

Ratios below were calculated with the WCAG relative-luminance formula.

### Text and background pairs that pass

| Text colour | Background | Ratio | Result |
|-------------|------------|-------|--------|
| White | Forest | 12.43 : 1 | Pass (AAA) |
| Mint | Forest | 11.05 : 1 | Pass (AAA) |
| Forest | White | 12.43 : 1 | Pass (AAA) |
| Forest | Mint | 11.05 : 1 | Pass (AAA) |
| Ink | White | 17.00 : 1 | Pass (AAA) |
| Ink | Mint | 15.11 : 1 | Pass (AAA) |
| Ink | Orange | 6.90 : 1 | Pass (AA) |
| White | Leaf | 5.18 : 1 | Pass (AA) |
| Leaf | White | 5.18 : 1 | Pass (AA) |
| Leaf | Mint | 4.60 : 1 | Pass (AA, narrow margin) |
| White | Chili | 5.20 : 1 | Pass (AA) |
| Chili | White | 5.20 : 1 | Pass (AA) |
| Chili | Mint | 4.62 : 1 | Pass (AA, narrow margin) |
| Orange | Forest | 5.04 : 1 | Pass (AA) |

### Pairs that fail: do not use for text

| Text colour | Background | Ratio | Result |
|-------------|------------|-------|--------|
| Orange | White | 2.46 : 1 | **Fail** |
| Orange | Mint | 2.19 : 1 | **Fail** |

### Rules that follow from the results

1. **Orange is never body text on a light background.** Use it for fills, borders, icons and dots, or as text on Forest only (for example the "Receiver" and "Food business" chips on the Profile header).
2. **Text on an Orange fill is Ink**, never white.
3. **Pending labels such as "In review" use Ink** (or Forest) text, with an Orange dot or icon beside them. The mockup shows orange text for this label, which fails AA on white, so it should be changed in the build.
4. **Leaf on Mint and Chili on Mint pass by a small margin.** Keep this text at 14px or larger and do not lighten either colour.
5. **Never rely on colour alone.** Every state also has a text label: "Done", "In review", "Approved", "Required", "Optional".
6. Disabled buttons (such as "Submit for approval" before the required files are added) are exempt from contrast rules, but keep the explanatory text under them in Ink.

---

## 3. Components and states

| Component | Style |
|-----------|-------|
| Primary button | Forest fill, white text, rounded corners, full width on mobile |
| Secondary button | White fill, Forest border and text ("Refresh status") |
| Disabled button | Faded Mint-green fill, muted text |
| Link / text button | Leaf text ("Replace", "Upload file"); neutral grey-green for "Log out" on the waiting screen |
| Focus ring | Leaf, at least 2px, visible on every interactive element |
| Chip / badge | Mint fill with Forest text; outlined Orange chips on Forest backgrounds |
| Required tag | Orange-tinted pill with Ink text |
| Optional tag | Mint pill with Forest text |
| Success state | Leaf check icon with the label "Done" |
| Pending state | Orange ring icon with the label "In review" |
| Error / destructive | Chili text or fill ("Log out", validation errors) |
| Cards | White, 1px soft border, large radius |
| Touch targets | At least 44 x 44 px |

---

## 4. Screens

### Screen 5: Upload documents

Step 3 of 4 in onboarding.

- **Progress bar:** four segments. Completed steps are Leaf, the current step is Orange, the remaining step is a pale tint. A text label "Step 3 of 4" sits above it.
- **Heading:** "Upload your documents", with a line explaining that documents are checked before the account is approved and that files may be JPG, PNG or PDF, up to 5 MB each.
- **Document cards:**
  1. Business license: *Required*, with the hint "FSSAI or local trade license". The uploaded state shows the file name (for example `license_front.pdf`) in a Mint row with a **Replace** action.
  2. Owner ID proof: *Required*, with the hint "Aadhaar, PAN or Voter ID". Empty state shows a dashed Leaf drop area labelled **+ Upload file**.
  3. Photo of your kitchen or venue: *Optional*, with the hint "Helps us verify your location". Empty state is the same dashed area.
- **Submit button:** "Submit for approval". It is disabled until both required documents are added, with the helper text "Add the 2 required documents to continue".
- **Validation:** reject files over 5 MB or of the wrong type with a Chili error message under the card.

### Screen 6: Waiting for approval

- **Illustration:** clock icon in an Orange-tinted circle.
- **Heading:** "Waiting for approval", with the text "We are reviewing your documents. This usually takes 1 to 2 working days."
- **Status timeline** (vertical, in a white card):
  1. Account created: Done
  2. Email verified: Done
  3. Documents submitted: Done
  4. Admin approval: In review (current step, bold)
- **Actions:** "Refresh status" (secondary button) and a text link "Log out".
- Completed steps use Leaf check icons. The current step uses an Orange ring.

### Screen 7: Profile

- **Header:** Forest background with rounded bottom corners. It shows an Orange avatar with the user's initial, the name, the email, and outlined chips for the user's role and type (for example "Receiver" and "Food business").
- **Organization card:**
  - Organization name, with an **Approved** badge (Mint fill, Leaf check).
  - Rows: Type, Area, Daily capacity.
- **Menu list:** Edit profile, My documents, Change password, each with a chevron.
- **Log out:** the last row, in Chili text with a Chili chevron.

---

## 5. Typography and spacing

- The mockups use a rounded geometric sans-serif for headings and a clean sans-serif for body text. The exact font files are not specified in the mockups; confirm them before development.
- Body text: 14px or larger. Small labels such as tags and captions: 11px or larger in the mockups, but use 12px minimum in the build.
- Use a consistent 4px spacing scale (4, 8, 12, 16, 24, 32).
- Screen padding on mobile: 16px.

---

## 6. Accessibility checklist

- [ ] Every text and background pair is listed in section 2 as passing.
- [ ] Orange is not used for text on light backgrounds.
- [ ] Status is shown with an icon and a text label, not colour alone.
- [ ] All interactive elements have a visible focus ring.
- [ ] Touch targets are at least 44 x 44 px.
- [ ] Form inputs have labels, and errors are written in text under the field.
- [ ] Upload areas can be used with the keyboard, not only by tapping.
- [ ] Animations respect `prefers-reduced-motion`.

---

## 7. Notes for development

- The Django templates created earlier (`base.html`, `base.css`) use a different, earlier green palette. Replace its colour variables with the six above so the web app matches these screens.
- Keep the palette in one place (the `:root` block above) and refer to colours by variable name everywhere.
- Re-check contrast whenever a colour or background changes.
