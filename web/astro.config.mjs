// @ts-check
import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import mdx from '@astrojs/mdx';

// Static export deployed as Worker assets. No Cloudflare adapter needed —
// the existing `worker/index.ts` handles `/api/chat`; everything else falls
// through to the static `dist/` output served by Workers Assets.
//
// The corpus at /pages/* used to be a Starlight route group; it's now a
// custom route (src/pages/pages/[...slug]/index.astro) rendered inside the
// shared BaseLayout + AppShell, so every page uses one shell. MDX is
// registered explicitly here (Starlight used to provide it) for the journey
// pages.
export default defineConfig({
  site: 'https://abolitionist.ljs.app',
  output: 'static',
  trailingSlash: 'always',
  integrations: [react(), mdx()],
});
