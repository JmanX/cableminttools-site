# CableMint marketing localization · phase 2

English is the authoritative source. The home, Company Plan, Device Capture and standalone PoE and CCTV storage calculator pages now have static, crawlable Spanish, Brazilian Portuguese and French variants, reciprocal hreflang and x-default. The ten calculators in Field Tools use a presentation-only locale dictionary, with the existing /field-tools/ URL, optional lang=es, pt-BR or fr and #calculators fragment. Project, authentication, billing and Company workspace routes remain unmodified; saved results retain their original English canonical labels and numeric values. The pricing page, remaining marketing pages, authenticated workspace surfaces, checkout, legal copy, videos and screenshots are not translated in this phase. Native-language review is pending.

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
