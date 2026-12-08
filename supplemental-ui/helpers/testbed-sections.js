'use strict'

// The sections of the left navigation: the test bed (ROOT) first, then each documentation set.
// A section shows the navigation of the version of the current page, or of the default version.
//
//   {{#each (testbed-sections)}} ... {{/each}}

const ORDER = ['ROOT', 'cam', 'sheetdesign']

module.exports = ({ data: { root } }) => {
  const { site, page } = root
  const rank = (component) => {
    const index = ORDER.indexOf(component.name)
    return index < 0 ? ORDER.length : index
  }
  return Object.values(site.components || {})
    .sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name))
    .map((component) => {
      const current = !!page.component && page.component.name === component.name
      const version = current ? page.componentVersion : component.latest
      if (!version || !version.navigation) return undefined
      return {
        name: component.name,
        isRoot: component.name === 'ROOT',
        current,
        title: String(component.title).replace(/^FreeCAD\s+/, ''),
        url: version.url,
        displayVersion: version.displayVersion,
        navigation: version.navigation,
      }
    })
    .filter(Boolean)
}
