// MAGI
import { defineConfig } from 'vite';
import { voidPlugin } from 'void';
import { roomPages } from './site/pages.ts';

export default defineConfig(({ command, isPreview }) => ({
  base: process.env.PAGES_BASE || (command === 'build' || isPreview ? '/diorama/' : '/'),
  appType: 'mpa',
  environments: {
    client: { build: { rolldownOptions: { input: { main: 'index.html', section: 'section.html' } } } },
  },
  plugins: [roomPages(), voidPlugin()],
}));
// /MAGI
