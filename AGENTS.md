# Fed Memes

- Keep backend, iOS extensions, and bot behavior aligned at their API boundaries. Use existing surface-specific tests/builds; validate the surface that changed.
- External iOS testing must exercise Messages > + > Fed Memes > search > send. Maintain the relevant tester guide in docs/testing when that flow changes.
- Preserve the Cloudflare R2 storage decision; switching providers requires an explicit cost analysis.
