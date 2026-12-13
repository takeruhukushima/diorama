// MAGI
import { defineConfig } from 'void/config';

export default defineConfig({
  output: 'static',
  routing: { trailingSlash: true },
  inference: { appType: 'static', outputDir: 'dist/client' },
});
// /MAGI
