// SPDX-License-Identifier: LGPL-2.1-or-later
'use strict'

// Set the default ("latest") version of a component, and the order of its versions.
//
// Antora puts a named version (for example `wiki-2026-08`) before a numeric version (`26.3`), and
// takes the first version that is not a prerelease as the latest. For CAM that is the wiki
// snapshot. This extension makes a version from the playbook the latest, without a change to the
// content branches.
//
//   - require: ./lib/default-version.js
//     components:
//       cam:
//         default: '26.3'
//         order: [dev, '26.3', wiki-2026-08]

module.exports.register = function ({ config }) {
  const settings = config.components || {}
  this.once('contentClassified', ({ contentCatalog }) => {
    const logger = this.getLogger('default-version')
    for (const [name, wanted] of Object.entries(settings)) {
      const component = contentCatalog.getComponent(name)
      if (!component) {
        logger.warn(`component ${name} not found`)
        continue
      }
      const versions = component.versions
      if (wanted.order) {
        const rank = (v) => {
          const index = wanted.order.indexOf(v.version)
          return index < 0 ? wanted.order.length : index
        }
        versions.sort((a, b) => rank(a) - rank(b))
      }
      if (wanted.default) {
        const latest = versions.find((v) => v.version === String(wanted.default))
        if (!latest) {
          logger.warn(`component ${name} has no version ${wanted.default}`)
          continue
        }
        // `latest` is a getter on some Antora versions; define it again as a value.
        Object.defineProperty(component, 'latest', { value: latest, writable: true, configurable: true, enumerable: true })
        const first = versions[0]
        if (first !== latest && first.prerelease) {
          Object.defineProperty(component, 'latestPrerelease', { value: first, writable: true, configurable: true, enumerable: true })
        } else {
          delete component.latestPrerelease
        }
      }
    }
  })
}
