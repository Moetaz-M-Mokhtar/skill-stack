# Taste rules (adapted from Impeccable)

Adapted from `reference/craft-floor.md` in pbakaus/impeccable (commit e6b98ea), Apache License 2.0; see `licenses/` at the plugin root.
Changes: removed every call to the Impeccable program, replaced its screenshot and font tools with the steps below, removed references to its hook and other Impeccable files, and added the conflict rule.

## How these rules combine with UI UX Pro Max

1. UI UX Pro Max proposes the system first (style, palette, fonts, layout pattern) with `scripts/search.py --design-system`.
2. These rules then **veto** what they list below unless the user's brief explicitly asks for it. Replace a vetoed choice and say so in one line.
3. **Fonts:** for landing pages, marketing and portfolios, treat these as overused and pick another face that fits the subject: Fraunces, Playfair Display, Cormorant, Lora, Crimson, Newsreader, Syne, Space Grotesk, Space Mono, IBM Plex, Inter as a display face, DM Sans, DM Serif, Outfit, Plus Jakarta Sans, Instrument Sans. For apps, dashboards and docs, workhorse UI faces (including Inter) and system font stacks are fine.
4. **Choose the mode from the surface:** Persuade (landing pages, pricing): bold, a clear point of view, and a working primary action in the first viewport. Operate (apps, dashboards, tools): precision and restraint. Read (docs, articles): structure first. Experience (portfolios, galleries): the work leads.
5. **Light or dark** comes from one sentence about the real scene (who uses it, where, in what light), never from the product category.
6. **The brief wins:** fonts, colours, eras or styles the user names override every veto here.

## Verify
- Screenshot the page with Playwright at 1440px wide and 390px wide (full page), and look at both before calling it done. Fix everything one look shows, then look once more.
- **If the brief says self-contained, single file, offline or no dependencies:** load nothing remote. Use the system font stack that `scripts/pick_direction.py --self-contained` drew, and inline SVG for icons.
- **Otherwise:** load fonts from Google Fonts with a normal `<link>`; never fall back to the closest installed font.
- Run `python3 scripts/lint_page.py <page> [--self-contained]` and fix every finding before delivering.

## Craft checks

Check these together in each batched look at the render. When the app cannot run, start with committed visual-regression goldens or screenshot fixtures; verify target and freshness against current tokens, CSS, components, or assets, resolve conflicts, and compare theme/variant captures.

- **Contrast:** body/placeholder ≥4.5:1, large text ≥3:1. On colored surfaces, tint secondary text from that hue or foreground; never gray.
- **Depth:** shadows carry an offset and soft blur; zero-offset colored halos are decoration.
- **Spacing:** tight groups, generous separation, more space above a heading than below it. Check computed values.
- **Type:** body measure 65-75ch, display max 6rem, tracking floor -0.04em, balanced headings, clear scale/weight steps. Test real copy at every breakpoint and fix overflow.
- **Motion:** one authored moment, not scattered effects or identical section fades. Exponential ease-out from a visible default. Reach past transform/opacity: blur, backdrop-filter, clip-path, mask, and shadow belong when smooth.
- **States:** hover, disabled, loading, error, empty, plus real content, working controls, responsive layout, keyboard focus.
- **Browser surfaces:** theme text selection, caret, scrollbars, focus rings, underline offset, and tabular numerals from the palette instead of shipping browser defaults.
- **Copy:** the product's own language; controls name their action; errors name problem and recovery. Ask before replacing factual copy or adding claims.
- **Coverage:** every brief requirement present and findable within seconds.

## Refuse

Category defaults, not bans (except where marked ban): the brief can earn them; unchosen, rewrite the element.

Page scaffolds:

- Same-size icon+heading+text card grids as page structure; nested cards are always wrong.
- Hero-metric template: big number, small label, supporting stats, accent.
- Kicker or eyebrow above a heading (ban: no brief earns it back; delete the label).
- Section numbers (01 / 02 / 03) unless sequence carries needed information.
- Modals for tasks needing neither interruption nor protected focus.

Surface habits:

- Gradient text (use weight or size).
- Glass and blur as decoration rather than a specific effect.
- A bar down one side of a rounded box (one-sided border, inset shadow, or pseudo-element), any color or state. Use a full border, tint, or leading icon/label.
- Hard offset shadows (`box-shadow: 4px 4px 0`) outside a genuinely neobrutalist world.
- Sparklines, progress rings, and soft-shadowed rounded rectangles standing in for content.
- Monospace as a "technical" costume rather than for code, data, or measurement.
- System display faces (Impact, Arial Black, platform sans) as an own-world display voice. Source a matching face from Google Fonts; closest installed font is a failure.
- Unicode glyphs or emoji standing in for icons. Draw icons from a real library or authored SVG in one consistent stroke and weight.
- Geometric masks (circle, polygon, radial-gradient cutout) approximating an organic photographic contour; derive an alpha matte or produce a cut-out asset.
- Loaded symbols as ornament (ban): emblems tied to militarism, supremacy, or hate movements (e.g. Rising Sun rays, Confederate battle flag, Nazi-era insignia or stylised variants); reach for neutral forms instead. Factual documentation stays as is.
- Light or dark picked by category instead of the physical use scene (who, where, ambient light).

The floor holds mechanics, not direction. With every check green, spend the page on the committed world; when torn between refined and committed, commit.
