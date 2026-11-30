# One short "related cities" paragraph per city page (HTML). Links go up to the province hub or the Canada page and sideways to real neighbours.
L = lambda slug, text: f'<a href="/online-quran-classes-{slug}/">{text}</a>'
HUB = lambda slug, text: f'<a href="/online-quran-classes-{slug}/">{text}</a>'
RELATED = {
 'toronto': f"Toronto families often ask about the neighbouring cities. The same teachers and the same Eastern clock apply in {L('scarborough','Scarborough')}, {L('mississauga','Mississauga')} and {L('brampton','Brampton')}, and the {HUB('ontario','Ontario page')} compares all eight Ontario cities side by side.",
 'scarborough': f"Scarborough is part of the City of Toronto, so many families also read the {L('toronto','Toronto page')}. For the wider region see {L('mississauga','Mississauga')}, {L('brampton','Brampton')} and the {HUB('ontario','Ontario page')}.",
 'mississauga': f"Mississauga borders Toronto and Brampton. Families on the other side of the boundary can read the {L('toronto','Toronto')} and {L('brampton','Brampton')} pages, and the {HUB('ontario','Ontario page')} lists every Ontario city.",
 'brampton': f"Brampton sits next to Mississauga and Toronto. See {L('mississauga','Mississauga')} and {L('toronto','Toronto')}, or compare all eight Ontario cities on the {HUB('ontario','Ontario page')}.",
 'ottawa': f"Ottawa runs on the same Eastern clock as {L('montreal','Montreal')} and {L('toronto','Toronto')}. The {HUB('ontario','Ontario page')} compares all eight Ontario cities.",
 'london': f"London, Ontario sits between {L('windsor','Windsor')} and {L('kitchener-waterloo','Kitchener-Waterloo')} in southwestern Ontario. The {HUB('ontario','Ontario page')} compares all eight Ontario cities.",
 'windsor': f"Windsor is the westernmost Ontario city on our list. Its southwestern neighbours are {L('london','London')} and {L('kitchener-waterloo','Kitchener-Waterloo')}, and the {HUB('ontario','Ontario page')} compares them all.",
 'kitchener-waterloo': f"Kitchener-Waterloo is within reach of {L('toronto','Toronto')}, {L('mississauga','Mississauga')} and {L('london','London')}. See all eight Ontario cities on the {HUB('ontario','Ontario page')}.",
 'montreal': f"Montreal runs on the same Eastern clock as {L('ottawa','Ottawa')} and {L('toronto','Toronto')}. The {HUB('canada','Canada page')} lists every city we teach in, grouped by province and clock.",
 'calgary': f"Calgary and {L('edmonton','Edmonton')} share Alberta Time. The {HUB('alberta','Alberta page')} compares the two cities.",
 'edmonton': f"{L('calgary','Calgary')} is on the same Alberta Time. The {HUB('alberta','Alberta page')} compares the two cities.",
 'vancouver': f"{L('surrey','Surrey')} is in Metro Vancouver on the same Pacific Time. The {HUB('british-columbia','British Columbia page')} compares the two cities.",
 'surrey': f"{L('vancouver','Vancouver')} is next door in Metro Vancouver on the same Pacific Time. The {HUB('british-columbia','British Columbia page')} compares the two cities.",
 'halifax': f"Halifax is on Atlantic Time, one hour ahead of Eastern, so {L('montreal','Montreal')} and {L('toronto','Toronto')} are one hour behind it. The {HUB('canada','Canada page')} lists every city we teach in, grouped by province and clock.",
 'winnipeg': f"Winnipeg runs on Manitoba Standard Time (UTC-5), the same offset as Eastern Standard Time in winter and one hour behind Eastern Daylight Time in summer. The {HUB('canada','Canada page')} lists every city we teach in.",
}
