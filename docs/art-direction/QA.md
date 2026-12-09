# Acceptance checklist

Score each visual criterion 0–2 (0 absent, 1 partial, 2 strong). Proposed approval threshold: 14/16, no zero. User approval remains mandatory.

- [ ] Narrative: scene communicates a specific product idea.
- [ ] Detail: meaningful environmental and material detail, not empty vector scenery.
- [ ] Composition: readable focal hierarchy at thumbnail size.
- [ ] Depth: convincing perspective and layered environment.
- [ ] Light: motivated lighting, color separation and local reflections.
- [ ] Character: distinctive original design, consistent anatomy and accessories.
- [ ] Craft: clean intentional contours, coherent texture, no obvious generation artifacts.
- [ ] Consistency: matches approved style frame and other assets.

Technical gates (all must pass):
- [ ] Live text and controls remain accessible, keyboard navigable and readable.
- [ ] Desktop and mobile compositions tested; no critical subject cropping.
- [ ] Static fallback and prefers-reduced-motion supported.
- [ ] Loop has no visible jump, morphing or flicker.
- [ ] Assets optimized; no unexpected layout shift or unacceptable loading regression.
- [ ] Rights and provenance recorded; no unlicensed reference artwork in production.

Agent handoff: deliver asset manifest with file path, section, dimensions, format, prompt, reference IDs, model/settings, rights status, and approval status. Show before/after screenshots and list unresolved decisions. Do not silently substitute a simpler style if generation fails.
