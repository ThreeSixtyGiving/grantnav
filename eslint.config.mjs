import path from 'node:path';
import { fileURLToPath } from 'node:url';
import js from '@eslint/js';
import { FlatCompat } from '@eslint/eslintrc';
import tseslint from 'typescript-eslint';
import html from 'eslint-plugin-html';
import { defineConfig } from 'eslint/config';
import globals from 'globals';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const compat = new FlatCompat({
    baseDirectory: __dirname,
    recommendedConfig: js.configs.recommended,
    allConfig: js.configs.all
});

export default tseslint.config(
    {
      files: ['grantnav/frontend/templates/**/*.html'],
      plugins: { html },
      languageOptions: {
        globals: {
            ...globals.browser,
            ...globals.jquery,
            URI: 'readonly',
        },
        ecmaVersion: 'latest',
        sourceType: 'script',
      },
      rules: {
          'comma-dangle': 'error',
          'no-extra-semi': 'error',
          'semi': ['error', 'always'],
          camelcase: 'off',
      }
    },
    {
        files: ['grantnav/frontend/ts/**/*.ts'],
        extends: [...tseslint.configs.recommended],
        rules: {
        // Turn off base rules that conflict with TypeScript equivalents
        'no-unused-vars': 'off',
        '@typescript-eslint/no-unused-vars': ['error', { argsIgnorePattern: '^_' }],
        'no-use-before-define': 'off',
        '@typescript-eslint/no-use-before-define': 'error',
        '@typescript-eslint/no-explicit-any': 'warn',
        },
    }
);
