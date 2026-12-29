import { defineConfig } from 'astro/config';
// The account's own domain answers for every project page, so GitHub sends sahiljangra12.github.io/sahil-labs/ to this address.
export const SITE = process.env.SITE_ORIGIN || 'https://sahillab.com';
export default defineConfig({
  site: SITE,
  base: process.env.BASE_PATH || '/sahil-labs',
  trailingSlash: 'always',
  output: 'static',
  build: { format: 'directory', inlineStylesheets: 'never' },
  devToolbar: { enabled: false },
  compressHTML: true,
});
