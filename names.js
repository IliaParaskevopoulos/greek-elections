// Names written on the maps: main cities on geographic maps, provinces on cartograms.

// main cities with their municipality code and the position of their centres [name, code, longitude, latitude], most
// important first: where two names collide, the first one stays
const CITIES = [
    ['Athens', '38001', 23.727, 37.984],
    ['Thessaloniki', '06002', 22.944, 40.64],
    ['Patras', '31005', 21.735, 38.246],
    ['Heraklion', '56004', 25.134, 35.339],
    ['Larissa', '23004', 22.417, 39.639],
    ['Volos', '24003', 22.943, 39.362],
    ['Ioannina', '20005', 20.851, 39.665],
    ['Piraeus', '42005', 23.647, 37.942],
    ['Chania', '59007', 24.018, 35.513],
    ['Rhodes', '54012', 28.226, 36.434],
    ['Kalamata', '50002', 22.11, 37.039],
    ['Alexandroupoli', '02001', 25.874, 40.848],
    ['Serres', '12006', 23.547, 41.086],
    ['Trikala', '25003', 21.768, 39.555],
    ['Kavala', '03002', 24.412, 40.937],
    ['Lamia', '36004', 22.434, 38.9],
    ['Chalkida', '34008', 23.599, 38.463],
    ['Kozani', '16004', 21.789, 40.3],
    ['Komotini', '05003', 25.407, 41.119],
    ['Agrinio', '30001', 21.408, 38.621],
    ['Katerini', '11002', 22.503, 40.271],
    ['Xanthi', '04003', 24.883, 41.135],
    ['Drama', '01002', 24.147, 41.15],
    ['Veria', '08002', 22.204, 40.523],
    ['Corfu', '27002', 19.92, 39.624],
    ['Tripoli', '47005', 22.373, 37.51],
    ['Karditsa', '22002', 21.921, 39.365],
    ['Rethymno', '58005', 24.473, 35.366],
    ['Mytilene', '51004', 26.555, 39.107],
    ['Chios', '53003', 26.135, 38.371],
    ['Corinth', '48002', 22.932, 37.938],
    ['Ermoupoli', '55017', 24.941, 37.445],
    ['Kos', '54006', 27.287, 36.893],
    ['Pyrgos', '32007', 21.442, 37.675],
    ['Sparti', '49005', 22.43, 37.074],
    ['Nafplio', '46004', 22.806, 37.568],
    ['Arta', '18001', 20.986, 39.16],
    ['Preveza', '21003', 20.751, 38.959],
    ['Igoumenitsa', '19001', 20.266, 39.504],
    ['Florina', '17003', 21.409, 40.781],
    ['Kastoria', '15002', 21.269, 40.517],
    ['Grevena', '14001', 21.428, 40.084],
    ['Kilkis', '09001', 22.875, 40.993],
    ['Polygyros', '13004', 23.443, 40.379],
    ['Edessa', '10001', 22.047, 40.801],
    ['Livadeia', '33004', 22.875, 38.436],
    ['Thebes', '33003', 23.319, 38.325],
    ['Karpenisi', '35002', 21.792, 38.914],
    ['Zakynthos', '26001', 20.9, 37.787],
    ['Argostoli', '28001', 20.489, 38.176],
    ['Lefkada', '29001', 20.706, 38.831],
    ['Samos', '52001', 26.976, 37.757],
    ['Agios Nikolaos', '57001', 25.719, 35.19],
]

const PROVINCES = ["Drama", "Evros", "Kavala", "Xanthi", "Rhodope", "Thessa-loniki A", "Thessa-loniki B", "Imathia", "Kilkis", "Pella", "Pieria", "Serres", "Chalki-diki", "Grevena", "Kastoria", "Kozani", "Florina", "Arta", "Thesprotia", "Ioannina", "Preveza", "Karditsa", "Larissa", "Magnesia", "Trikala", "Zakynthos", "Corfu", "Kefalonia", "Lefkada", "Aetolia-Acarnania", "Achaea", "Elis", "Boeotia", "Euboea", "Evrytania", "Phthiotis", "Phocis", "Athens A", "Athens B1", "Athens B2", "Athens B3", "Piraeus A", "Piraeus B", "East Attica", "West Attica", "Argolis", "Arcadia", "Corinthia", "Laconia", "Messenia", "Lesbos", "Samos", "Chios", "Dodeca-nese", "Cyclades", "Heraklion", "Lasithi", "Rethymno", "Chania"]

/** A province name on one or two short lines: broken between words, or at the hyphen marked above. */
function provinceName(id) {
    const name = (window.mergedProvinces?.has(id) && MERGED_NAMES[id]) || PROVINCES[+id - 1] || id
    const space = name.indexOf(' ')
    if (name.includes('-')) {
        const [a, b] = name.split('-')
        return [a + '-', b]
    }
    return space > 1 && name.length > 8 ? [name.slice(0, space), name.slice(space + 1)] : [name]
}

// abbreviations which cutting a name short would not give
const SHORTENED = { 'Aetolia-Acarnania': ['Aetolia', 'Aet.'], 'East Attica': ['E. Attica', 'E. Att.'], 'West Attica': ['W. Attica', 'W. Att.'], 'Thessaloniki A': ['Thess. A', 'Th. A'], 'Thessaloniki B': ['Thess. B', 'Th. B'], 'Athens B1': ['Ath. B1', 'B1'], 'Athens B2': ['Ath. B2', 'B2'], 'Athens B3': ['Ath. B3', 'B3'], 'Athens A': ['Ath. A', 'A'], 'Piraeus A': ['Pir. A', 'P. A'], 'Piraeus B': ['Pir. B', 'P. B'] }

/**
 * A name as written in a square: in full if it fits, else cut short with a full stop ("Bizk.", "Pon."), keeping at
 * least three letters. Undefined if not even that fits.
 *
 * @param {string} name
 * @param {(text: string) => boolean} fits
 */
function fittedName(name, fits) {
    if (fits(name)) return name
    const cuts = SHORTENED[name] || Array.from({ length: Math.max(0, name.length - 4) }, (_, i) => `${name.slice(0, name.length - 2 - i).replace(/[ -]+$/, '')}.`)
    return cuts.find(fits)
}

/** The usual short form of a province or community name. */
const shortName = (name = '') =>
    name.replace(/^(Comunidad Foral de|Comunidad de|Comunitat|Principado de|Región de|Ciudad Autónoma de) /, '').split('/')[0]

/**
 * Map labels of the main cities: a dot on each, its name to the top right. On a Dorling cartogram of municipalities
 * the name goes to the top right of the municipality's circle instead, wherever that has moved to.
 */
function cityLabels(project, dorling) {
    // Ceuta and Melilla are named by their boxes
    return CITIES.map(([text, code, lon, lat]) => {
        const [x, y] = project([lon, lat])
        const label = { text, x, y, class: 'city', anchor: 'start' }
        return dorling ? { ...label, follow: code, dx: 1, dy: -1 } : { ...label, marker: true, dx: 4, dy: -3 }
    })
}

/** Names of provinces or communities in the middle of their circles on a Dorling cartogram. */
function regionSymbolLabels(regions, level) {
    const path = d3.geoPath()
    // a box's title already names its only community; the Canary Islands have two provinces to tell apart
    return regions.filter((f) => insetOf(f.id, level) < (level === 'ccaa' ? 0 : 1)).map((f) => {
        const [x, y] = path.centroid(largestPart(f))
        const text = level === 'provinces' ? provinceName(f.id).join(' ').replace('- ', '') : shortName(f.properties.na)
        return { text, x, y, class: 'cell', follow: f.id, dy: 3.5 }
    })
}
