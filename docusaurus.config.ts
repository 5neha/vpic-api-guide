import type {Config} from '@docusaurus/types';
import type * as Preset from '@docusaurus/preset-classic';

const config: Config = {
  title: 'NHTSA vPIC API Guide',
  tagline: 'A practical guide to the free federal VIN decoding API',
  url: 'https://5neha.github.io',
  baseUrl: '/vpic-api-guide/',
  organizationName: '5neha',
  projectName: 'vpic-api-guide',
  trailingSlash: false,
  onBrokenLinks: 'throw',
  onDuplicateRoutes: 'throw',
  favicon: 'img/logo.svg',
  presets: [
    [
      'classic',
      {
        docs: {
          routeBasePath: '/',
          sidebarPath: './sidebars.ts',
          editUrl: 'https://github.com/5neha/vpic-api-guide/edit/main/',
          showLastUpdateTime: false,
        },
        blog: false,
        theme: {customCss: require.resolve('./src/css/custom.css')},
      } satisfies Preset.Options,
    ],
  ],
  themeConfig: {
    colorMode: {
      defaultMode: 'light',
      disableSwitch: false,
      respectPrefersColorScheme: true,
    },
    tableOfContents: {
      minHeadingLevel: 2,
      maxHeadingLevel: 3,
    },
    navbar: {
      title: 'NHTSA vPIC API Guide',
      logo: {alt: 'vPIC guide logo', src: 'img/logo.svg'},
      items: [
        {to: '/', label: 'Guide', position: 'left'},
        {
          href: 'https://5neha.github.io/vpic-api-docs/',
          label: 'API Documentation',
          position: 'right',
        },
      ],
    },
    footer: {
      style: 'light',
      links: [
        {
          title: 'Project',
          items: [
            {label: 'API Documentation', href: 'https://5neha.github.io/vpic-api-docs/'},
            {label: 'OpenAPI 3.1', href: 'https://5neha.github.io/vpic-api-docs/openapi/vpic.yaml'},
            {label: 'Verification report', href: 'https://5neha.github.io/vpic-api-docs/reports/endpoint-verification.html'},
          ],
        },
        {
          title: 'More',
          items: [
            {label: 'Guide source', href: 'https://github.com/5neha/vpic-api-guide'},
            {label: 'Official NHTSA API', href: 'https://vpic.nhtsa.dot.gov/api/'},
          ],
        },
      ],
      copyright: 'Guide verified against vPIC 4.10 (17 October 2026). Not affiliated with NHTSA.',
    },
  } satisfies Preset.ThemeConfig,
};

export default config;