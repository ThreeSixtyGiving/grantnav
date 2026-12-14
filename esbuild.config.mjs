import esbuild from 'esbuild';

const config = {
    entryPoints: [
        'grantnav/frontend/ts/datatables.ts',
        'grantnav/frontend/ts/pages/base.ts'
    ],
    bundle: true,
    outdir: 'grantnav/frontend/static/js',
    sourcemap: false,
    treeShaking: true,
    target: ['es2020'],
    format: 'esm',
    loader: {
        '.svg': 'dataurl'
    }
}

await esbuild.build(config);
    export default config;
