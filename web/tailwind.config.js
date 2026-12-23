const names = 'primary primary-fg secondary accent bg paper elevated ink muted subtle stroke control link pale active hover focus disabled success warning error info road trail strength core swim recovery nutrition'.split(' ')
module.exports = {
  content: ['./app/**/*.{ts,tsx}'],
  theme: {extend: {colors: Object.fromEntries(names.map(name => [name, 'var(--'+name+')']))}},
  plugins: []
}
