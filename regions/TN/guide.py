# Tennessee field guide entries.
# (wikipedia title, common name, scientific name, category, flag, notes)
# category: animals | toxic | edible | invasive | crops
# flag: danger | toxic | caution | ok | invasive | crop
# UNVERIFIED: written from general knowledge and public sources (TWRA, UT Extension), Dec 2026.
E = []
def add(*a): E.append(a)

# ---- animals and hazards ----
add("Crotalus horridus", "Timber rattlesnake", "Crotalus horridus", "animals", "danger",
    "The largest and most dangerous of Tennessee's four venomous snakes, found across the state. Yellow, tan or dark with dark V-shaped crossbands and a black tail ending in a rattle. A bite is a medical emergency.")
add("Agkistrodon contortrix", "Copperhead", "Agkistrodon contortrix", "animals", "danger",
    "Found statewide and the most common venomous snake in Tennessee. Copper to tan with darker hourglass-shaped bands; young have a yellow tail tip. Often in leaf litter, woodpiles and rock walls. Bites are rarely fatal but always need medical care.")
add("Agkistrodon piscivorus", "Cottonmouth (water moccasin)", "Agkistrodon piscivorus", "animals", "danger",
    "West Tennessee and the western edge of Middle Tennessee, in swamps, sloughs and slow water. Does not occur in East Tennessee; snakes seen there are harmless water snakes. Heavy body, shows a white mouth when threatened. Leave every water snake alone.")
add("Sistrurus miliarius", "Pygmy rattlesnake", "Sistrurus miliarius", "animals", "danger",
    "Small (usually under 2 ft) and rarely seen, in parts of southwest Middle Tennessee and West Tennessee. The tiny rattle sounds like an insect buzz. Bites need medical care.")
add("Latrodectus mactans", "Southern black widow", "Latrodectus mactans", "animals", "danger",
    "Shiny black spider with a red hourglass underneath. Webs in woodpiles, sheds, crawl spaces and under outdoor furniture. Bites cause severe cramping. Seek care, especially for children and the elderly.")
add("Brown recluse spider", "Brown recluse", "Loxosceles reclusa", "animals", "danger",
    "Common in Tennessee homes, closets, attics and stored boxes. Tan with a darker violin shape on the back. Bites can turn into a slow-healing wound. Shake out clothes, shoes and bedding that have been stored. See a doctor for a bite that spreads, blisters or darkens.")
add("Amblyomma americanum", "Lone star tick", "Amblyomma americanum", "animals", "caution",
    "Very common in Tennessee woods, fields and yards. Can carry disease and can trigger an allergy to red meat. Check your body and pets after time outdoors.")
add("Dermacentor variabilis", "American dog tick", "Dermacentor variabilis", "animals", "caution",
    "Can carry Rocky Mountain spotted fever, which is not rare in Tennessee. Fever, headache and a spotted rash days after a tick bite need a doctor quickly.")
add("American black bear", "Black bear", "Ursus americanus", "animals", "caution",
    "East Tennessee mountains and the Cumberland Plateau. Secure garbage, pet food and bird feeders and never feed bears. If you meet one, stay calm, back away slowly and do not run.")
add("Red imported fire ant", "Red imported fire ant", "Solenopsis invicta", "animals", "caution",
    "Spreading in southern Tennessee counties. Reddish ants that swarm when a mound is disturbed; stings burn and form white pustules. Swelling of the face or trouble breathing is an emergency: call 911.")
add("Coyote", "Coyote", "Canis latrans", "animals", "caution",
    "Found statewide. Rarely a danger to people, but keep small pets and chickens in at night and never feed them.")

# ---- toxic plants ----
add("Toxicodendron radicans", "Poison ivy", "Toxicodendron radicans", "toxic", "toxic",
    "Leaves of three, often a hairy vine on trees and fences, with whitish berries. The oil causes a rash even from dead vines. Never burn it. Wash skin with soap and cool water soon after contact.")
add("Toxicodendron pubescens", "Poison oak", "Toxicodendron pubescens", "toxic", "toxic",
    "Low shrub with three lobed, oak-like leaflets, in dry woods and sandy ground. Same rash as poison ivy.")
add("Toxicodendron vernix", "Poison sumac", "Toxicodendron vernix", "toxic", "toxic",
    "Shrub of wet ground and swamps with 7-13 leaflets on red stems and hanging whitish berries. Rash is often worse than poison ivy. Harmless sumacs have red, upright berry clusters.")
add("Conium maculatum", "Poison hemlock", "Conium maculatum", "toxic", "toxic",
    "Tall plant of roadsides and field edges with lacy carrot-like leaves, white flower umbrellas and smooth stems with purple blotches. One of the most toxic plants in North America. Never eat any wild carrot-family plant. Wear gloves to pull it.")
add("Cicuta maculata", "Spotted water hemlock", "Cicuta maculata", "toxic", "toxic",
    "Wet ditches, creek banks and marshes. Among the most toxic plants in North America and looks like edible carrot-family plants.")
add("Datura stramonium", "Jimsonweed", "Datura stramonium", "toxic", "toxic",
    "Weedy plant with white or purple trumpet flowers and spiny seed pods. All parts cause delirium, a racing heart and can be fatal.")
add("Phytolacca americana", "American pokeweed", "Phytolacca americana", "toxic", "toxic",
    "Tall plant with purple stems and dark berry clusters. Roots, berries and mature leaves are toxic. Traditional 'poke sallet' uses only very young leaves boiled in changes of water; do not try it without someone experienced.")
add("Ageratina altissima", "White snakeroot", "Ageratina altissima", "toxic", "toxic",
    "Woodland plant with flat clusters of small white flowers in late summer and fall. Poisonous to livestock, and milk from cows that eat it once caused deadly 'milk sickness' in people.")
add("Kalmia latifolia", "Mountain laurel", "Kalmia latifolia", "toxic", "toxic",
    "Evergreen shrub of the mountains and plateau with cup-shaped pink or white flowers. Leaves are toxic, and so is honey made mainly from it or rhododendron.")
add("Podophyllum peltatum", "Mayapple", "Podophyllum peltatum", "toxic", "toxic",
    "Umbrella-like leaves in colonies on the forest floor. Roots, leaves, seeds and unripe fruit are poisonous. Only the fully ripe yellow fruit is eaten, and only in small amounts.")
add("Aesculus glabra", "Buckeye", "Aesculus spp.", "toxic", "toxic",
    "Trees with hand-shaped leaves and shiny brown nuts in a husk. The nuts look like chestnuts but are poisonous raw.")
add("Amanita bisporigera", "Destroying angel and other wild mushrooms", "Amanita spp.", "toxic", "danger",
    "Pure white mushrooms with a ring and a cup at the base that cause liver failure, often after a day with no symptoms. Do not eat any wild mushroom unless an expert identified it in person.")

# ---- edible / useful ----
add("Asimina triloba", "Pawpaw", "Asimina triloba", "edible", "ok",
    "Small native tree in creek bottoms. Green, mango-shaped fruit ripens in late summer to early fall and tastes like banana custard. Eat the pulp only; skin and seeds are not eaten and some people get stomach upset.")
add("Diospyros virginiana", "American persimmon", "Diospyros virginiana", "edible", "ok",
    "Orange fruit about an inch across. Only eat it when fully soft and wrinkly, usually after the first frosts; unripe fruit is painfully astringent.")
add("Rubus allegheniensis", "Blackberry", "Rubus spp.", "edible", "ok",
    "Thorny canes in fields and woods edges. Ripe black berries in early to mid summer. Black raspberries (hollow when picked) ripen a little earlier.")
add("Vitis rotundifolia", "Muscadine grape", "Vitis rotundifolia", "edible", "ok",
    "Native vine, mainly in the southern half of the state. Thick-skinned grapes ripen late summer.")
add("Juglans nigra", "Black walnut", "Juglans nigra", "edible", "ok",
    "Round green husks fall in autumn. Husks stain hands dark. Nuts are rich and keep well once dried.")
add("Carya ovata", "Shagbark hickory", "Carya ovata", "edible", "ok",
    "Tree with shaggy, peeling bark. Sweet nuts in fall in a four-part husk.")
add("Sambucus nigra", "Elderberry", "Sambucus nigra subsp. canadensis", "edible", "caution",
    "Flat clusters of dark purple berries in late summer. Berries must be fully ripe and cooked. Raw berries, leaves, stems and roots cause nausea and vomiting.")
add("Allium tricoccum", "Ramps (wild leeks)", "Allium tricoccum", "edible", "caution",
    "Spring plant of the mountain woods with broad leaves and a strong onion-garlic smell. Deadly look-alikes (lily of the valley, false hellebore) do not smell of onion. Harvesting is banned in the Great Smoky Mountains National Park.")
add("Allium canadense", "Wild onion", "Allium canadense", "edible", "caution",
    "Grass-like leaves that smell of onion when crushed. If it does not smell of onion, do not eat it: death camas looks similar.")
add("Morchella", "Morel mushrooms", "Morchella spp.", "edible", "caution",
    "Spring mushrooms with a honeycomb cap that is hollow inside from cap to stem. False morels are toxic and are not fully hollow. Always cook. Only eat with expert identification.")
add("Taraxacum officinale", "Dandelion", "Taraxacum officinale", "edible", "ok",
    "Young leaves for salad or cooking, flowers can be eaten, roots roasted. Avoid lawns and roadsides that may have been sprayed.")
add("Cercis canadensis", "Eastern redbud", "Cercis canadensis", "edible", "ok",
    "Small tree with bright pink-purple flowers in early spring. Flowers are edible raw.")

# ---- invasive ----
add("Pueraria montana", "Kudzu", "Pueraria montana var. lobata", "invasive", "invasive",
    "Vine that smothers trees, poles and buildings. Leaves, flowers and roots are edible when cooked, but it spreads aggressively. Do not plant it.")
add("Lonicera japonica", "Japanese honeysuckle", "Lonicera japonica", "invasive", "invasive",
    "Vine with fragrant white-to-yellow flowers. Nectar is harmless to sip, but the black berries are not food.")
add("Rosa multiflora", "Multiflora rose", "Rosa multiflora", "invasive", "invasive",
    "Arching thorny shrub with clusters of small white flowers that forms walls in pastures. Hips are edible but tiny.")
add("Elaeagnus umbellata", "Autumn olive", "Elaeagnus umbellata", "invasive", "invasive",
    "Shrub with silvery undersides on the leaves and red speckled berries in fall. The berries are edible and tart, but the shrub crowds out native plants.")
add("Ailanthus altissima", "Tree of heaven", "Ailanthus altissima", "invasive", "invasive",
    "Fast-growing tree with long compound leaves and a rancid peanut-butter smell when crushed. Hosts the spotted lanternfly. Sap can irritate skin.")
add("Ligustrum sinense", "Chinese privet", "Ligustrum sinense", "invasive", "invasive",
    "Dense shrub of creek banks and fencerows with small white flowers and blue-black berries. The berries are toxic.")

# ---- garden crops: Middle Tennessee planting windows ----
add("Pea", "Garden peas", "Pisum sativum", "crops", "crop", "Seed mid-February to March. Cool season; finishes when summer heat arrives.")
add("Potato", "Irish potatoes", "Solanum tuberosum", "crops", "crop", "Plant seed pieces mid-March to early April. Green potatoes are toxic; keep tubers covered with soil.")
add("Onion", "Onions", "Allium cepa", "crops", "crop", "Sets or transplants in March.")
add("Lettuce", "Lettuce", "Lactuca sativa", "crops", "crop", "March-April and again August-September. Bolts and turns bitter in heat.")
add("Spinach", "Spinach", "Spinacia oleracea", "crops", "crop", "March and again late August-September.")
add("Cabbage", "Cabbage", "Brassica oleracea (Capitata)", "crops", "crop", "Transplants March-April, and late July-August for fall.")
add("Broccoli", "Broccoli", "Brassica oleracea (Italica)", "crops", "crop", "Transplants March-April, and late July-August for fall.")
add("Collard greens", "Collards and kale", "Brassica oleracea (Acephala)", "crops", "crop", "March-April and July-August. Very reliable; frost makes them sweeter and they hold into winter.")
add("Turnip", "Turnips and turnip greens", "Brassica rapa", "crops", "crop", "March-April and August.")
add("Radish", "Radish", "Raphanus sativus", "crops", "crop", "March-April and September. Ready in about a month.")
add("Carrot", "Carrots", "Daucus carota", "crops", "crop", "March-April and July-August.")
add("Tomato", "Tomatoes", "Solanum lycopersicum", "crops", "crop", "Transplants after the last frost, late April-May; a second planting in June gives a fall crop. Stake or cage.")
add("Bell pepper", "Peppers", "Capsicum annuum", "crops", "crop", "Transplants in May once soil is warm.")
add("Green bean", "Bush beans", "Phaseolus vulgaris", "crops", "crop", "Late April through July, every few weeks for a steady supply.")
add("Sweet corn", "Sweet corn", "Zea mays", "crops", "crop", "April to June. Plant in blocks, not single rows, so it pollinates.")
add("Zucchini", "Summer squash", "Cucurbita pepo", "crops", "crop", "May to July. Watch for squash vine borer and squash bugs.")
add("Cucumber", "Cucumber", "Cucumis sativus", "crops", "crop", "May to July.")
add("Okra", "Okra", "Abelmoschus esculentus", "crops", "crop", "May to June, once soil is warm. Thrives in summer heat.")
add("Cowpea", "Southern peas (cowpeas)", "Vigna unguiculata", "crops", "crop", "May to July. Tolerates heat and poor soil.")
add("Sweet potato", "Sweet potatoes", "Ipomoea batatas", "crops", "crop", "Plant slips mid-May to June. Dig before the first fall frost.")
add("Pumpkin", "Pumpkins and winter squash", "Cucurbita spp.", "crops", "crop", "Seed in June for an October harvest. Cured winter squash stores for months.")
add("Watermelon", "Watermelon", "Citrullus lanatus", "crops", "crop", "May, in warm soil and full sun.")
