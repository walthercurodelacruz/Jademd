import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import path from 'path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
  build: {
    rollupOptions: {
      output: {
        entryFileNames: 'assets/[name].js',
        chunkFileNames: 'assets/[name].js',
        assetFileNames: 'assets/[name].[ext]',
        manualChunks(id) {
          if (!id.includes('node_modules')) return;
          if (id.includes('@excalidraw')) return 'excalidraw';
          if (id.includes('mermaid') || id.includes('cytoscape') || id.includes('dagre') || id.includes('elkjs')) return 'mermaid';
          if (id.includes('katex')) return 'katex';
          if (id.includes('@codemirror') || id.includes('@lezer')) return 'codemirror';
          if (id.includes('@tiptap') || id.includes('prosemirror')) return 'tiptap';
        },
      },
    },
  },
  server: {
    port: 5173,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:3030',
        changeOrigin: true,
      },
      '/ws': {
        target: 'ws://127.0.0.1:3030',
        ws: true,
      },
    },
  },
});
