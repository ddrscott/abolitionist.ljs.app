// Single source of truth for the app's cross-page navigation. Every sidebar
// (there is now only one — AppSidebar) renders from this list, so links can
// never drift between pages again.
export type NavItem = { href: string; label: string; external?: boolean };

export const NAV: NavItem[] = [
  { href: '/questions/', label: 'Questions' },
  { href: '/bingo/', label: 'Bingo' },
  { href: '/norman/', label: 'Norman Statement' },
  { href: '/pages/', label: 'Articles' },
  { href: '/pages/journey/', label: 'Journey' },
];

export const NAV_EXTERNAL: NavItem[] = [
  { href: 'https://abolitionistsrising.com', label: 'Abolitionists Rising', external: true },
  { href: 'https://freethestates.org', label: 'Free the States', external: true },
];
