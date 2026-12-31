# Guide de démonstration Packet Tracer — Projet QoS CH de Troyes (RE15)

## 1. Architecture de la maquette (`projet QoS.pkt`)

La topologie reproduit les 3 sites + le PRA définis au Jalon 2 :
- **Hôpital Simone Veil (site principal)** :
  - Datacenter (`SW-DC-SV`, `VLAN 100` — `10.10.100.0/24`) : `SRV-TELEMETRIE` (`.10`), `SRV-TOIP-CME` (`.20`), `SRV-DPI-VDI` (`.40`), `SRV-PACS` (`.50`)
  - Cœur / Distribution (`SW-CORE-SV`) + Routeur de sortie WAN/Internet (`CE-SIMONE-VEIL`, Cisco `2911`)
  - Accès (`SW-ACCES-SV`) : 7 VLANs par profil (`VLAN 10` Vital `CS5`, `VLAN 20` VoIP `EF`, `VLAN 30` Vidéo `AF41`, `VLAN 40` Soignants DPI/VDI `AF31`, `VLAN 50` PACS/Caméras `AF21`, `VLAN 60` Admin `DF`, `VLAN 70` Invités `CS1`)
  - Sortie Internet (`FW-INTERNET` → `SRV-INTERNET` `203.0.113.10`)
- **WAN MPLS opérateur** : `PE-MPLS-1` ↔ `PE-MPLS-2` (routage dynamique OSPF Area 0)
- **Résidence Comte Henri (WAN 200 Mb/s)** : `CE-COMTE-HENRI` + `SW-COMTE-HENRI` (`10.20.x.0/24`)
- **EHPAD de Nazareth (WAN 200 Mb/s)** : `CE-NAZARETH` + `SW-NAZARETH` (`10.30.x.0/24`)
- **Site de secours / PRA (WAN 1 Gb/s)** : `CE-PRA` + `SRV-BACKUP-PRA` (`10.40.70.10`, `CS1`)

## 2. Table de correspondance DSCP / ToS à montrer en démo live

| Classe | VLAN | Exemple d'hôte | DSCP | Valeur décimale | Champ ToS (hex dans PDU PT) |
|---|---|---|---|---|---|
| 1 · Vital | 10 | `APPEL-CH-CS5` (`10.20.10.10`) | `CS5` | 40 | `0xA0` |
| 2 · Voix | 20 | `VOIP-CH-EF` (`10.20.20.10`) | `EF` | 46 | `0xB8` |
| 3 · Vidéo interactive | 30 | `VISIO-SV-AF41` (`10.10.30.10`) | `AF41` | 34 | `0x88` |
| 4 · Transactionnel | 40 | `VDI-CH-AF31` (`10.20.40.10`) | `AF31` | 26 | `0x68` |
| 5 · Volumineux | 50 | `PACS-SV-AF21` (`10.10.50.10`) | `AF21` | 18 | `0x48` |
| 6 · Standard | 60 | `ADMIN-CH-DF` (`10.20.60.10`) | `DF` | 0 | `0x00` |
| 7 · Moindre effort | 70 | `INVITE-CH-CS1` (`10.20.70.10`) / `SRV-BACKUP-PRA` | `CS1` | 8 | `0x20` |
| 8 · Contrôle réseau | — | Paquets OSPF inter-routeurs | `CS6` | 48 | `0xC0` |

*(Rappel : le champ IPv4 `DSCP` occupe les 6 bits de poids fort de l'octet `DS FIELD / ToS`, donc `ToS = DSCP << 2`, ex. `46 × 4 = 184 = 0xB8` pour `EF`.)*

## 3. Scénario de démo live pour l'oral (3 minutes)

1. **Vérifier la convergence OSPF (mode Realtime)** :
   - Ouvrir la CLI de `CE-COMTE-HENRI` → `show ip ospf neighbor` et `show ip route`.
   - Depuis `APPEL-CH-CS5`, faire `ping 10.10.100.10` (`SRV-TELEMETRIE`) → connectivité inter-sites validée.
2. **Montrer le marquage DSCP en direct (mode Simulation)** :
   - Filtrer sur `ICMP` dans le panneau Simulation.
   - Envoyer un PDU simple de `APPEL-CH-CS5` (`10.20.10.10`) vers `SRV-TELEMETRIE` (`10.10.100.10`).
   - Cliquer sur le paquet à son arrivée sur `CE-COMTE-HENRI` :
     - **Inbound PDU Details** : `DSCP: 0x00` (non marqué en sortie du poste — principe de frontière de confiance).
     - **Outbound PDU Details** (vers `PE-MPLS-2`) : **`DSCP: 0x28` / `ToS: 0xA0` (`CS5 = 40`)** — le routeur CE a classifié et marqué le flux !
   - Répéter avec `VOIP-CH-EF` → `SRV-TOIP-CME` (`EF = 46`, `ToS = 0xB8`) puis `INVITE-CH-CS1` → `SRV-INTERNET` (`CS1 = 8`, `ToS = 0x20`).
3. **Vérifier les compteurs MQC en CLI** :
   - Sur `CE-COMTE-HENRI` : `show policy-map interface GigabitEthernet0/1.10` et `show policy-map interface GigabitEthernet0/0`.
   - Expliquer que les mécanismes de congestion avancés (WRED, policing strict, MPLS EXP) sont documentés dans `configs/qos_production_ios_reference.txt` et évalués quantitativement via la simulation Python (limites connues de Packet Tracer).
