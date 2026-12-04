# (wikipedia title, common name, scientific name, category, flag, notes)
# category: animals | toxic | edible | invasive | crops
# flag: danger | toxic | caution | ok | invasive | crop
E = []
def add(*a): E.append(a)

# ---- animals and hazards ----
add("Crotalus adamanteus", "Eastern diamondback rattlesnake", "Crotalus adamanteus", "animals", "danger",
    "Florida's largest venomous snake, usually 3-6 ft. Dark diamonds with pale borders, and a rattle. Lives in pine flatwoods, palmetto scrub and dry uplands. A bite is a medical emergency.")
add("Crotalus horridus", "Timber (canebrake) rattlesnake", "Crotalus horridus", "animals", "danger",
    "Mainly north Florida and the northern peninsula, in wet woods and swamp edges. Gray or tan with dark crossbands, a rusty stripe down the back, and a black tail with a rattle.")
add("Dusky pygmy rattlesnake", "Dusky pygmy rattlesnake", "Sistrurus miliarius barbouri", "animals", "danger",
    "Small, usually 1-2 ft. The tiny rattle sounds like an insect buzz. Common in Central Florida flatwoods and around yards near wetlands. Bites are painful and need medical care.")
add("Agkistrodon piscivorus", "Florida cottonmouth", "Agkistrodon piscivorus conanti", "animals", "danger",
    "Heavy-bodied snake near ponds, ditches and swamps. Shows a white mouth when threatened. Often confused with harmless water snakes, so leave every water snake alone.")
add("Micrurus fulvius", "Eastern coral snake", "Micrurus fulvius", "animals", "danger",
    "Red, yellow and black bands, with red touching yellow. Shy, small mouth, but the venom affects the nerves and symptoms can be delayed. Always get medical care. Do not rely on a rhyme alone: leave all banded snakes alone.")
add("Agkistrodon contortrix", "Copperhead", "Agkistrodon contortrix", "animals", "danger",
    "Panhandle only; not found in Central Florida. Copper-brown with hourglass-shaped crossbands.")
add("Latrodectus mactans", "Southern black widow", "Latrodectus mactans", "animals", "danger",
    "Shiny black spider with a red hourglass underneath. Webs in woodpiles, sheds, meter boxes and under outdoor furniture. Bites cause severe cramping. Seek care, especially for children and the elderly.")
add("Brown widow spider", "Brown widow", "Latrodectus geometricus", "animals", "caution",
    "Tan to brown with an orange hourglass and spiky egg sacs. Very common around Florida homes. Bites are usually milder than a black widow's but can still need care.")
add("Red imported fire ant", "Red imported fire ant", "Solenopsis invicta", "animals", "caution",
    "Reddish ants that swarm when a mound is disturbed. Stings burn and form white pustules. Swelling of the face or trouble breathing is an emergency: call 911. After floods, ants can form floating rafts.")
add("Portuguese man o' war", "Portuguese man o' war", "Physalia physalis", "animals", "danger",
    "Blue-purple float on the beach or water. Tentacles still sting when washed up. Rinse with seawater (not fresh water), pick off tentacles with gloves or tweezers, then soak in hot water. Breathing trouble needs 911.")
add("American alligator", "American alligator", "Alligator mississippiensis", "animals", "danger",
    "Found in nearly every Florida freshwater body. Stay well back, never feed them, keep pets away from the water's edge, and do not swim at dawn, dusk or night.")
add("Amblyomma americanum", "Lone star tick", "Amblyomma americanum", "animals", "caution",
    "Common in Florida woods and brush. Can carry disease and can trigger an allergy to red meat. Check your body and pets after time outdoors.")
add("Aedes aegypti", "Yellow fever mosquito", "Aedes aegypti", "animals", "caution",
    "Bites in the daytime and breeds in tiny amounts of standing water: bottle caps, plant saucers, buckets, tires. Dump standing water weekly. Numbers surge after hurricanes and heavy rain.")
add("American black bear", "Florida black bear", "Ursus americanus floridanus", "animals", "caution",
    "Present on wooded edges around Central Florida. Secure garbage and pet food and never feed bears. If you meet one, stay calm, back away slowly and do not run.")

# ---- toxic plants ----
add("Toxicodendron radicans", "Poison ivy", "Toxicodendron radicans", "toxic", "toxic",
    "Leaves of three, often a hairy vine on trees and fences, with white berries. The oil causes a rash even from dead vines. Never burn it. Wash skin with soap and cool water soon after contact.")
add("Metopium toxiferum", "Poisonwood", "Metopium toxiferum", "toxic", "toxic",
    "Mainly South Florida and the Keys. Black spots on leaves from dried sap. Causes a severe rash like poison ivy. Do not burn.")
add("Hippomane mancinella", "Manchineel", "Hippomane mancinella", "toxic", "toxic",
    "Coastal south Florida (Keys and the Everglades coast). Every part is toxic: milky sap burns skin and eyes, the apple-like fruit is poisonous, and smoke irritates. Do not shelter under it in rain.")
add("Nerium oleander", "Oleander", "Nerium oleander", "toxic", "toxic",
    "Common hedge with pink, red or white flowers. Every part is very toxic and affects the heart. Never use branches as skewers or burn them. Dangerous to children and pets.")
add("Cycas revoluta", "Sago palm", "Cycas revoluta", "toxic", "toxic",
    "Common in landscaping and not a true palm. Seeds and leaves are toxic, especially to dogs (liver failure).")
add("Cicuta maculata", "Spotted water hemlock", "Cicuta maculata", "toxic", "toxic",
    "Wet ditches and marshes. Among the most toxic plants in North America and looks like edible carrot-family plants. Never eat any wild carrot-family plant unless an expert has identified it.")
add("Ricinus communis", "Castor bean", "Ricinus communis", "toxic", "toxic",
    "Tall plant with big star-shaped leaves and spiny seed pods, planted as an ornamental and common as a roadside escape. The seeds contain ricin; a few chewed seeds can kill a child.")
add("Brugmansia", "Angel's trumpet", "Brugmansia spp.", "toxic", "toxic",
    "Shrub with large hanging trumpet flowers. All parts cause delirium, hallucinations and can be fatal.")
add("Zamia integrifolia", "Coontie", "Zamia integrifolia", "toxic", "toxic",
    "Native low cycad that looks like a fern with a cone. Raw tissue is toxic; it was traditionally processed by people who knew how. Do not try it.")
add("Abrus precatorius", "Rosary pea", "Abrus precatorius", "toxic", "toxic",
    "Vine with red-and-black seeds. One chewed seed can be fatal. Invasive in south Florida. Never wear or play with the seeds.")
add("Dieffenbachia", "Dumb cane", "Dieffenbachia spp.", "toxic", "toxic",
    "Common houseplant and landscape plant. Chewing it causes intense mouth burning and swelling.")
add("Lantana camara", "Lantana", "Lantana camara", "toxic", "toxic",
    "Common hedge with multicolored flower clusters and blue-black berries. The berries are toxic to people and pets.")
add("Phytolacca americana", "American pokeweed", "Phytolacca americana", "toxic", "toxic",
    "Tall plant with purple stems and dark berry clusters. Roots, berries and mature leaves are toxic. Do not eat it.")

# ---- edible / useful ----
add("Sabal palmetto", "Cabbage palm (sabal palm)", "Sabal palmetto", "edible", "caution",
    "Florida's state tree. The heart (bud) is edible but harvesting it kills the tree: emergency use only. The black fruits are also eaten.")
add("Serenoa repens", "Saw palmetto", "Serenoa repens", "edible", "caution",
    "Low palm with sharp-toothed leaf stems. Ripe berries are eaten but taste strong and can upset the stomach.")
add("Opuntia humifusa", "Eastern prickly pear", "Opuntia humifusa", "edible", "caution",
    "Native cactus. Pads and ripe red fruit are edible once the spines AND the tiny glochids are removed. Use thick gloves or tongs, and burn or scrape them off. Wash the fruit well.")
add("Vitis rotundifolia", "Muscadine grape", "Vitis rotundifolia", "edible", "ok",
    "Native vine on fences and in woods. Thick-skinned grapes ripen late summer. Eat the pulp and juice; seeds and skin are tough.")
add("Rubus trivialis", "Southern dewberry", "Rubus trivialis", "edible", "ok",
    "Thorny trailing vine. Ripe black berries in spring.")
add("Callicarpa americana", "American beautyberry", "Callicarpa americana", "edible", "ok",
    "Native shrub with bright purple berry clusters in fall. Berries are edible but bland and slightly astringent.")
add("Sambucus nigra", "Elderberry", "Sambucus nigra subsp. canadensis", "edible", "caution",
    "Berries must be fully ripe and cooked. Raw berries, leaves, stems and roots cause nausea and vomiting.")
add("Passiflora incarnata", "Maypop (passionflower)", "Passiflora incarnata", "edible", "ok",
    "Native vine with elaborate flowers. Eat the fruit when it turns yellow-green and slightly wrinkled.")
add("Diospyros virginiana", "Common persimmon", "Diospyros virginiana", "edible", "caution",
    "Eat only when fully soft and dark. Unripe fruit is painfully astringent. Ripens in fall.")
add("Coccoloba uvifera", "Sea grape", "Coccoloba uvifera", "edible", "ok",
    "Coastal tree with round leathery leaves. Ripe purple fruit is edible; the large seed is not.")
add("Typha latifolia", "Common cattail", "Typha latifolia", "edible", "caution",
    "Wetland plant. Young shoots, pollen and rhizomes are edible, but plants absorb pollutants, so collect only from clean water. Young shoots can look like toxic wild iris: do not eat unless sure.")
add("Taraxacum officinale", "Dandelion", "Taraxacum officinale", "edible", "ok",
    "Leaves, flowers and roots are edible. Avoid lawns that may have been sprayed.")
add("Portulaca oleracea", "Purslane", "Portulaca oleracea", "edible", "caution",
    "Fleshy weed with reddish stems and clear juice, edible raw or cooked. Do not confuse with spurges, which have milky sap and are toxic.")
add("Oxalis stricta", "Yellow wood sorrel", "Oxalis stricta", "edible", "ok",
    "Clover-like heart-shaped leaflets, sour taste, small yellow flowers. Eat in small amounts.")
add("Bidens alba", "Spanish needle (beggarticks)", "Bidens alba", "edible", "ok",
    "Common weed with white-petaled flowers and black barbed seeds. Young leaves and flowers are eaten cooked or made into tea.")
add("Coconut", "Coconut palm", "Cocos nucifera", "edible", "ok",
    "Coastal palm in central and south Florida. Green coconuts are a safe drink; the meat is food.")
add("Morus rubra", "Red mulberry", "Morus rubra", "edible", "ok",
    "Tree with sweet red-to-black fruit in spring. Eat only ripe fruit; unripe fruit and sap can cause stomach upset.")
add("Loquat", "Loquat", "Eriobotrya japonica", "edible", "caution",
    "Yard tree with orange fruit in late winter and spring. The seeds are toxic: do not eat or crush them.")
add("Eugenia uniflora", "Surinam cherry", "Eugenia uniflora", "edible", "ok",
    "Hedge plant with ridged fruit. Eat only deep-red ripe fruit; spit out the seed.")

# ---- invasive ----
add("Schinus terebinthifolia", "Brazilian pepper", "Schinus terebinthifolia", "invasive", "invasive",
    "Invasive tree with red berries that resembles holly. Related to poison ivy and mango: sap and smoke can cause rashes and breathing problems. Do not burn it.")
add("Dioscorea bulbifera", "Air potato", "Dioscorea bulbifera", "invasive", "invasive",
    "Fast-growing vine with heart-shaped leaves and potato-like bulbils. The bulbils are toxic. Not a food.")
add("Imperata cylindrica", "Cogongrass", "Imperata cylindrica", "invasive", "invasive",
    "Aggressive invasive grass that spreads by rhizomes and burns hot. Do not mow it in seed and drive away; clean tools and vehicles.")
add("Melaleuca quinquenervia", "Melaleuca (paperbark)", "Melaleuca quinquenervia", "invasive", "invasive",
    "Invasive wetland tree with thick peeling papery bark. Oils can irritate skin and airways.")
add("Eichhornia crassipes", "Water hyacinth", "Eichhornia crassipes", "invasive", "invasive",
    "Floating plant with lavender flowers that chokes canals, lakes and drainage.")
add("Burmese python", "Burmese python", "Python bivittatus", "invasive", "invasive",
    "Giant invasive constrictor of the Everglades region, rarely seen in Central Florida. Report sightings to the FWC (1-888-483-4681). Do not handle one.")
add("Red lionfish", "Red lionfish", "Pterois volitans", "invasive", "danger",
    "Invasive reef fish with venomous spines that stay venomous after death. Handle only with puncture-proof gloves; the flesh is good eating once cleaned.")

# ---- garden crops: Central Florida planting windows ----
add("Tomato", "Tomato", "Solanum lycopersicum", "crops", "crop",
    "Transplants Feb-Mar and Aug-Sep. Stake plants. Heat above about 90 F stops fruit set. Cover on frost nights.")
add("Bell pepper", "Sweet pepper", "Capsicum annuum", "crops", "crop",
    "Transplants Feb-Apr and Aug-Sep. Handles heat better than tomatoes.")
add("Sweet potato", "Sweet potato", "Ipomoea batatas", "crops", "crop",
    "Plant slips Apr-Jul. Loves heat, low maintenance. Leaves are also edible. Harvest in 3-4 months.")
add("Collard greens", "Collards", "Brassica oleracea (Acephala)", "crops", "crop",
    "Seed or transplant Sep-Feb. Very reliable and frost makes them sweeter.")
add("Kale", "Kale", "Brassica oleracea (Acephala)", "crops", "crop", "Sep-Feb. Cool-season green.")
add("Cabbage", "Cabbage", "Brassica oleracea (Capitata)", "crops", "crop", "Transplants Sep-Jan. Cool season.")
add("Broccoli", "Broccoli", "Brassica oleracea (Italica)", "crops", "crop", "Transplants Sep-Jan. Cool season.")
add("Lettuce", "Lettuce", "Lactuca sativa", "crops", "crop", "Oct-Feb. Bolts and turns bitter in heat.")
add("Carrot", "Carrot", "Daucus carota", "crops", "crop", "Seed Oct-Jan in loose sandy soil.")
add("Radish", "Radish", "Raphanus sativus", "crops", "crop", "Sep-Apr. Ready in about a month.")
add("Green bean", "Bush bean", "Phaseolus vulgaris", "crops", "crop", "Feb-Apr and Aug-Oct.")
add("Cowpea", "Southern pea (cowpea)", "Vigna unguiculata", "crops", "crop",
    "Mar-Aug. Tolerates heat and poor sandy soil.")
add("Okra", "Okra", "Abelmoschus esculentus", "crops", "crop", "Mar-Aug. Thrives in summer heat.")
add("Cucumber", "Cucumber", "Cucumis sativus", "crops", "crop", "Feb-Apr and Aug-Sep.")
add("Zucchini", "Squash (summer)", "Cucurbita pepo", "crops", "crop", "Feb-Apr and Aug-Sep. Watch for squash vine borer.")
add("Sweet corn", "Sweet corn", "Zea mays", "crops", "crop", "Feb-Apr and Aug.")
add("Strawberry", "Strawberry", "Fragaria x ananassa", "crops", "crop", "Transplants Oct-Nov. Harvest Dec-Apr.")
add("Scallion", "Green onion", "Allium fistulosum", "crops", "crop", "Sep-Mar.")
add("Cassava", "Cassava", "Manihot esculenta", "crops", "caution",
    "Cuttings Mar-May. Must be cooked: raw cassava and bitter types contain cyanide compounds.")
