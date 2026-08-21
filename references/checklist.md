# Clone checklist

Score every row: **PASS** / **FAIL** / **N/A** (source does not have it). Required rows must PASS before the run is done. Quote source evidence (URL or handle list) vs target evidence (Admin GID or storefront URL).

## Catalog — required

| # | Item | Pass when |
|---|---|---|
| C1 | Products | Target product count ≈ public `products.json` after skipping gift cards, shipping-protection, store-service SKUs. Handles match. |
| C2 | Variants | Option names/values and prices match source `variants[]`. Buyable (`inventoryPolicy: CONTINUE`). |
| C3 | Media | Each catalog product has a featured image; shade/color variants swap to the variant image. |
| C4 | Collections | One collection per **live header / shop-by-collection** merchandising group, with the same product handles. Not every internal collection. |
| C5 | Online Store | Products and collections published to the Online Store publication. |

## IA / chrome — required

| # | Item | Pass when |
|---|---|---|
| N1 | Header nav | Same labels, **same order**, same count as the live desktop header (usually 4–6). Logo does not collide. |
| N2 | Header right | Live right-rail actions exist (shade/search/account/cart). Cart control opens a **drawer**, not `/cart`. |
| N3 | Announcement | Same copy as live (or the live rotating set). |
| N4 | Footer | Live column headings + links exist (Help / About / legal at minimum). |
| N5 | Pages | Live policy/content pages exist and render: about, shipping/returns, privacy, terms, contact, faq — only those the source actually has. |

## Home — required

| # | Item | Pass when |
|---|---|---|
| H1 | Hero | Image **visible** (non-zero naturalWidth, not white-on-white). Aspect ratio matches the asset. Heading + CTA match live copy. |
| H2 | Product grid | Cards show image, title, price. Hover shows a second image when the source card does. ATC/price bar matches live pattern. |
| H3 | Featured grouping | Home tabs or rows follow live (e.g. Bestsellers / New / category). |

## Home — should (if live has them)

| # | Item | Pass when |
|---|---|---|
| H4 | Shop-by-collection | Cards/images + labels + links match live. |
| H5 | Social proof | Press logos or quote rotation present. |
| H6 | Brand blocks | Founder quote, values, lookbook/quiz teaser if live has them. |

## Templates — required

| # | Item | Pass when |
|---|---|---|
| T1 | Collection | Grid of cloned products; title matches collection. |
| T2 | PDP | Two columns on desktop. Variants are chips (or the live control), not a leftover `<select>` if live uses swatches. ATC stays on the PDP. |
| T3 | PDP ATC | Button includes price when live does. Click adds the **selected** variant. |
| T4 | Cart drawer | Bag icon and ATC open a right-hand drawer. Lines show image, title, variant, qty, price. Empty copy matches live. Checkout goes to `/checkout`. Does **not** navigate to the cart page. |

## Out of scope unless the user insists

Licensed webfonts, review apps, shade-quiz apps, Klaviyo, video apps, pixel-perfect source theme JS, checkout branding beyond theme CSS.

Mark these **N/A** on the scoreboard. Do not fail the run for them.
