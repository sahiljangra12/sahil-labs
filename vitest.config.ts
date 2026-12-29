import { getViteConfig } from 'astro/config';
export default getViteConfig({ test: { include: ['tests/unit/**/*.test.ts'] } } as never, { site: 'https://sahillab.com', base: '/sahil-labs' });
