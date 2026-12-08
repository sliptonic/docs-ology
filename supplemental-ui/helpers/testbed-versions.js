'use strict'

// The versions of the whole site, for the one version selector of the header.
//
// A version is a FreeCAD release ('27.1', '26.3', 'wiki'), and each documentation set has some of
// them. For each version the selector goes to:
//   1. the same page in that version, if it exists;
//   2. else the landing page of the current documentation set in that version;
//   3. else the landing page of the first documentation set that has that version.
//
//   {{#each (testbed-versions)}} {{./url}} {{./displayVersion}} {{./current}} {{./missing}} {{/each}}

const ORDER = ['cam', 'sheetdesign']

module.exports = ({ data: { root } }) => {
  const { site, page } = root
  const components = Object.values(site.components || {})
    .filter((component) => component.name !== 'ROOT')
    .sort((a, b) => rank(a) - rank(b))
  function rank (component) {
    const index = ORDER.indexOf(component.name)
    return index < 0 ? ORDER.length : index
  }
  const onSet = page.component && page.component.name !== 'ROOT'
  const currentVersion = onSet ? page.version : (components[0] && components[0].latest && components[0].latest.version)

  // The site versions, in the order of the first documentation set that has them.
  const versions = []
  for (const component of components) {
    for (const componentVersion of component.versions) {
      if (!versions.find((item) => item.version === componentVersion.version)) {
        versions.push({ version: componentVersion.version, displayVersion: componentVersion.displayVersion })
      }
    }
  }
  const pageVersions = onSet && page.versions ? page.versions : []
  return versions.map((item) => {
    // Antora gives page.versions only for a component with more than one version.
    const samePage = (onSet && item.version === page.version && { url: page.url }) ||
      pageVersions.find((entry) => entry.version === item.version && !entry.missing)
    let url
    let missing = false
    if (samePage) {
      url = samePage.url
    } else {
      missing = onSet
      const own = onSet && page.component.versions.find((entry) => entry.version === item.version)
      const other = components.map((component) => component.versions.find((entry) => entry.version === item.version)).find(Boolean)
      url = (own || other).url
    }
    return { ...item, url, missing, current: item.version === currentVersion }
  })
}
