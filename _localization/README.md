# CableMint marketing localization · phase 4

English is authoritative. Phase 3 adds static translated Pricing pages, localized account and Personal Workspace controls and feedback in Field Tools, and shared locale preference cm_site_locale. Current calculation formulas, project data and device IDs, existing auth, protected data access, and checkout payloads are unchanged. PDF contents, stored results, certain scanner/provider messages, password recovery destination, and recordings remain in English. The Company workspace is independently deployed and not altered here; see COMPANY-HANDOFF.md and company-workspace-catalog.json. Native-language review remains pending.

**For subsequent edits:** update the English source and keyed catalog.json, then regenerate using Python 3 and lxml. Run `python _localization/generate.py SOURCE_DIR OUTPUT_DIR` for public marketing pages; run `python _localization/generate_field.py SOURCE_DIR OUTPUT_DIR` to regenerate the calculator shell and dictionary. The first Field Tools integration adds explicit presentation hooks; subsequent runs preserve the already-integrated shell. The service worker pins the locale script and language stylesheet; bump its cache version on changes. The generator fails if English visible copy or accessible attributes change without corresponding translations. Language-specific static URL paths are intentional. Preserve all functional links, IDs and scripts. Check desktop and mobile widths for French/Portuguese text expansion. Keep the localized Company demo copy synchronized if the video is replaced.

## Shared terminology for later workspace/mobile work

| English | Spanish (Latin America) | Portuguese (Brazil) | French |
|---|---|---|---|
| Device Capture (product name) | Device Capture | Device Capture | Device Capture |
| Device record | Registro de equipo | Registro de equipamento | Relevé d’équipement |
| Owner | Propietario | Proprietário | Propriétaire |
| Admin | Administrador | Administrador | Administrateur |
| Technician | Técnico | Técnico | Technicien |
| Field seat | Plaza de técnico de campo | Vaga de técnico de campo | Accès technicien de terrain |
| Gap / Punch list | Pendiente (Gap) / Lista de pendientes | Pendência (Gap) / Lista de pendências | Réserve (Gap) / Liste de réserves |
| Installed-device photo | Foto del equipo instalado | Foto do equipamento instalado | Photo de l’équipement installé |
| MAC address | Dirección MAC | Endereço MAC | Adresse MAC |
| Serial number | Número de serie | Número de série | Numéro de série |
| Offline capture | Registro sin conexión | Registro offline | Relevé hors ligne |
| Structured cabling | Cableado estructurado | Cabeamento estruturado | Câblage structuré |
| Access control | Control de acceso | Controle de acesso | Contrôle d’accès |
| PoE | PoE | PoE | PoE |
| Bitrate | Tasa de bits | Taxa de bits | Débit binaire |
| Bandwidth | Ancho de banda | Largura de banda | Bande passante |
| Voltage drop | Caída de tensión | Queda de tensão | Chute de tension |
| Patch panel | Panel de parcheo | Patch panel | Panneau de brassage |
| Fiber optic | Fibra óptica | Fibra óptica | Fibre optique |

Terminology references (technical vocabulary, not translations of CableMint copy): Cisco Spanish PoE documentation; Axis technical guides in Spanish, Brazilian Portuguese and French: https://help.axis.com/es-es/axis-os-web-interface-help , https://help.axis.com/pt-br/axis-p1368-e , https://help.axis.com/fr-fr/axis-p1265 . Native-speaker review pending, especially French and Brazilian Portuguese. Preserve identifiers and exact customer-entered values; do not translate model numbers, MAC addresses, serials, IDs or protocol acronyms.

Phase 4 adds translated storefronts (Spanish, Brazilian Portuguese, French). Static page labels and dynamic review UI live in the keyed catalog; store_scripts.py localizes only presentation during generation. The nine SKU IDs, prices, checkout URLs, review API, canonical purchase success and sign-in return routes, and analytics events are unchanged. Downloaded files, provider checkout, purchase success and provider errors may remain in English. The Field Tools store links now follow the selected language.
