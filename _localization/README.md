# CableMint marketing localization · phase 1

English is the authoritative source. Public routes: /, /company-plan/, /es/, /es/company-plan/, /pt-br/, /pt-br/company-plan/, /fr/, /fr/company-plan/. The translated pages use static, crawlable HTML and reciprocal hreflang, including x-default. Other pages, authenticated workspaces, checkout, calculator UI, legal copy and video/image text are not translated in phase 1. Do not imply otherwise in sales copy. Prices are explicitly USD (not converted to local currency). No auth, permissions, billing, or Company API changes: site-account-nav.js only translates presentation labels.

**For subsequent edits:** update the English source and keyed catalog.json, then regenerate using Python 3 and lxml. Run `python _localization/generate.py SOURCE_DIR OUTPUT_DIR`. The generator fails if English visible copy or accessible attributes change without corresponding translations. Language-specific static URL paths are intentional. Preserve all functional links, IDs and scripts. Check desktop and mobile widths for French/Portuguese text expansion. Keep the localized Company demo copy synchronized if the video is replaced.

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
