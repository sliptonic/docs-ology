'use strict'

// The sections of the left navigation: the test bed (ROOT) first, then each documentation set
// that has the version of the current page. On a test bed page, the version is the default
// version. A section shows the navigation of that version.
//
//   {{#each (testbed-sections)}} ... {{/each}}

const ORDER = ['ROOT', 'cam', 'sheetdesign']

module.exports = ({ data: { root } }) => {
  const { site, page } = root
  const rank = (component) => {
    const index = ORDER.indexOf(component.name)
    return index < 0 ? ORDER.length : index
  }
  const components = Object.values(site.components || {}).sort((a, b) => rank(a) - rank(b) || a.name.localeCompare(b.name))
  const onSet = page.component && page.component.name !== 'ROOT'
  const firstSet = components.find((component) => component.name !== 'ROOT')
  const version = onSet ? page.version : firstSet && firstSet.latest && firstSet.latest.version
  return components
    .map((component) => {
      const isRoot = component.name === 'ROOT'
      const componentVersion = isRoot ? component.latest : component.versions.find((entry) => entry.version === version)
      if (!componentVersion || !componentVersion.navigation) return undefined
      return {
        name: component.name,
        isRoot,
        current: !!page.component && page.component.name === component.name,
        title: String(component.title).replace(/^FreeCAD\s+/, ''),
        url: componentVersion.url,
        navigation: componentVersion.navigation,
      }
    })
    .filter(Boolean)
}
