#!/usr/bin/env python3
"""
Générateur de la topologie Cisco Packet Tracer 9.x pour le projet RE15 :
Plan QoS du Centre Hospitalier de Troyes (Hôpital Simone Veil + sites annexes + PRA).

Exécution :
    python build_pkt.py
Sortie :
    projet QoS.pkt
"""
from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Sequence

try:
    from pkt_core.builder.lab import Lab
except ImportError as exc:
    sys.exit(
        "Le paquet 'packet-tracer-pkt-format' (module pkt_core) est requis.\n"
        "Installez-le avec : pip install packet-tracer-pkt-format\n"
        f"Détail : {exc}"
    )

OUT_PATH = Path(__file__).resolve().parent / "projet QoS.pkt"


def link_cross(lab: Lab, a_id: str, a_port: str, b_id: str, b_port: str) -> None:
    """Ajoute un câble cuivre croisé (Router<->Router, Switch<->Switch, Router<->Host)."""
    lab.link(a_id, a_port, b_id, b_port, kind="copper")
    last_link = lab.net.find("LINKS")[-1]
    cable = last_link.find("CABLE")
    cable.find("TYPE").text = "eCrossOver"


def link_straight(lab: Lab, a_id: str, a_port: str, b_id: str, b_port: str) -> None:
    """Ajoute un câble cuivre droit (Router<->Switch, Switch<->Host)."""
    lab.link(a_id, a_port, b_id, b_port, kind="copper")


def common_qos_acls() -> list[str]:
    """ACLs de classification des 8 classes DiffServ (RFC 4594) du CH de Troyes."""
    return [
        "! === ACLs de classification par profil / classe QoS (8 classes DiffServ) ===",
        "ip access-list extended ACL-VITAL",
        " remark Classe 1 - Vital (CS5 / 40) : scopes, pompes, SpO2, anesthesie, telemetrie, appel malade",
        " permit ip 10.10.10.0 0.0.0.255 any",
        " permit ip 10.20.10.0 0.0.0.255 any",
        " permit ip 10.30.10.0 0.0.0.255 any",
        " permit ip any host 10.10.100.10",
        " permit ip host 10.10.100.10 any",
        "exit",
        "ip access-list extended ACL-VOIX",
        " remark Classe 2 - Voix (EF / 46) : ToIP, DECT IP",
        " permit ip 10.10.20.0 0.0.0.255 any",
        " permit ip 10.20.20.0 0.0.0.255 any",
        " permit ip 10.30.20.0 0.0.0.255 any",
        " permit ip any host 10.10.100.20",
        " permit ip host 10.10.100.20 any",
        "exit",
        "ip access-list extended ACL-VIDEO",
        " remark Classe 3 - Video interactive (AF41 / 34) : tele-expertise, Teams",
        " permit ip 10.10.30.0 0.0.0.255 any",
        "exit",
        "ip access-list extended ACL-TRANSAC",
        " remark Classe 4 - Transactionnel (AF31 / 26) : DPI, VDI, planif chir, GTB, RTLS",
        " permit ip 10.10.40.0 0.0.0.255 any",
        " permit ip 10.20.40.0 0.0.0.255 any",
        " permit ip 10.30.40.0 0.0.0.255 any",
        " permit ip any host 10.10.100.40",
        " permit ip host 10.10.100.40 any",
        "exit",
        "ip access-list extended ACL-VOLUMINEUX",
        " remark Classe 5 - Volumineux (AF21 / 18) : PACS / DICOM, videosurveillance",
        " permit ip 10.10.50.0 0.0.0.255 any",
        " permit ip any host 10.10.100.50",
        " permit ip host 10.10.100.50 any",
        "exit",
        "ip access-list extended ACL-STANDARD",
        " remark Classe 6 - Standard (DF / 0) : mail, intranet, bureautique",
        " permit ip 10.10.60.0 0.0.0.255 any",
        " permit ip 10.20.60.0 0.0.0.255 any",
        "exit",
        "ip access-list extended ACL-SCAVENGER",
        " remark Classe 7 - Moindre effort (CS1 / 8) : Wi-Fi invites, sauvegardes PRA",
        " permit ip 10.10.70.0 0.0.0.255 any",
        " permit ip 10.20.70.0 0.0.0.255 any",
        " permit ip 10.30.70.0 0.0.0.255 any",
        " permit ip 10.40.70.0 0.0.0.255 any",
        " permit ip any 10.40.70.0 0.0.0.255",
        "exit",
        "ip access-list extended ACL-CTRL",
        " remark Classe 8 - Controle reseau (CS6 / 48) : OSPF",
        " permit ospf any any",
        "exit",
    ]


def common_qos_policies() -> list[str]:
    """Class-maps & Policy-maps MQC (marquage DSCP + ordonnancement WAN LLQ/CBWFQ)."""
    return [
        "! === Class-maps d'entree (classification par ACL) ===",
        "class-map match-any CM-IN-VITAL",
        " match access-group name ACL-VITAL",
        "exit",
        "class-map match-any CM-IN-VOIX",
        " match access-group name ACL-VOIX",
        "exit",
        "class-map match-any CM-IN-VIDEO",
        " match access-group name ACL-VIDEO",
        "exit",
        "class-map match-any CM-IN-TRANSAC",
        " match access-group name ACL-TRANSAC",
        "exit",
        "class-map match-any CM-IN-VOLUMINEUX",
        " match access-group name ACL-VOLUMINEUX",
        "exit",
        "class-map match-any CM-IN-STANDARD",
        " match access-group name ACL-STANDARD",
        "exit",
        "class-map match-any CM-IN-SCAVENGER",
        " match access-group name ACL-SCAVENGER",
        "exit",
        "class-map match-any CM-IN-CTRL",
        " match access-group name ACL-CTRL",
        "exit",
        "! === Policy-map de marquage DSCP (frontiere de confiance) ===",
        "policy-map PM-MARK-INGRESS",
        " class CM-IN-VITAL",
        "  set ip dscp cs5",
        " class CM-IN-VOIX",
        "  set ip dscp ef",
        " class CM-IN-VIDEO",
        "  set ip dscp af41",
        " class CM-IN-TRANSAC",
        "  set ip dscp af31",
        " class CM-IN-VOLUMINEUX",
        "  set ip dscp af21",
        " class CM-IN-SCAVENGER",
        "  set ip dscp cs1",
        " class CM-IN-CTRL",
        "  set ip dscp cs6",
        " class CM-IN-STANDARD",
        "  set ip dscp default",
        " class class-default",
        "  set ip dscp default",
        "exit",
        "! === Class-maps de sortie WAN (correspondance sur DSCP) ===",
        "class-map match-any CM-OUT-VITAL",
        " match ip dscp cs5",
        "exit",
        "class-map match-any CM-OUT-VOIX",
        " match ip dscp ef",
        "exit",
        "class-map match-any CM-OUT-VIDEO",
        " match ip dscp af41",
        "exit",
        "class-map match-any CM-OUT-TRANSAC",
        " match ip dscp af31",
        "exit",
        "class-map match-any CM-OUT-VOLUMINEUX",
        " match ip dscp af21",
        "exit",
        "class-map match-any CM-OUT-SCAVENGER",
        " match ip dscp cs1",
        "exit",
        "class-map match-any CM-OUT-CTRL",
        " match ip dscp cs6",
        "exit",
        "! === Policy-map de sortie WAN (LLQ 10%+10% + CBWFQ) ===",
        "! Repartition WAN (total 100%): Vital 10% | Voix 10% | Video 20% | Transac 25% | Volum 15% | Std 12% | Scav 5% | Ctrl 3%",
        "policy-map PM-WAN-EGRESS",
        " class CM-OUT-VITAL",
        "  priority percent 10",
        " class CM-OUT-VOIX",
        "  priority percent 10",
        " class CM-OUT-VIDEO",
        "  bandwidth percent 20",
        " class CM-OUT-TRANSAC",
        "  bandwidth percent 25",
        " class CM-OUT-VOLUMINEUX",
        "  bandwidth percent 15",
        " class CM-OUT-CTRL",
        "  bandwidth percent 3",
        " class CM-OUT-SCAVENGER",
        "  bandwidth percent 5",
        " class class-default",
        "  bandwidth percent 12",
        "exit",
    ]


def build_vlan_subinterfaces(
    parent_if: str,
    site_octet: int,
    vlans: Sequence[tuple[int, str]],
) -> list[str]:
    """Génère les sous-interfaces 802.1Q avec marquage DSCP en entrée."""
    cfg = [
        f"interface {parent_if}",
        " description LAN Trunk 802.1Q",
        " no ip address",
        " no shutdown",
        "exit",
    ]
    for vid, desc in vlans:
        cfg.extend([
            f"interface {parent_if}.{vid}",
            f" description {desc}",
            f" encapsulation dot1Q {vid}",
            f" ip address 10.{site_octet}.{vid}.1 255.255.255.0",
            " service-policy input PM-MARK-INGRESS",
            " no shutdown",
            "exit",
        ])
    return cfg


def build_switch_config(
    hostname: str,
    vlans: Sequence[tuple[int, str]],
    trunks: Sequence[str],
    access_ports: Sequence[tuple[str, int, str]],
) -> list[str]:
    """Génère une config Cisco 2960 propre (VLANs, trunks, portfast sur accès)."""
    cfg = [
        f"hostname {hostname}",
        "no ip domain-lookup",
    ]
    for vid, name in vlans:
        cfg.extend([f"vlan {vid}", f" name {name}", "exit"])
    for tif in trunks:
        cfg.extend([
            f"interface {tif}",
            " description Trunk 802.1Q",
            " switchport mode trunk",
            " no shutdown",
            "exit",
        ])
    for aif, vid, desc in access_ports:
        cfg.extend([
            f"interface {aif}",
            f" description {desc}",
            " switchport mode access",
            f" switchport access vlan {vid}",
            " spanning-tree portfast",
            " no shutdown",
            "exit",
        ])
    return cfg


def build_topology(output_path: Path = OUT_PATH) -> None:
    lab = Lab()
    lab.prune_seed_devices()

    sv_vlans = [
        (10, "BIOMEDICAL_VITAL"),
        (20, "VOIP_TOIP"),
        (30, "VIDEO_TELEMED"),
        (40, "SOIGNANTS_DPI_VDI"),
        (50, "PACS_VIDEOSURV"),
        (60, "ADMINISTRATIF"),
        (70, "WIFI_INVITES"),
        (100, "DATACENTER"),
    ]
    ch_vlans = [
        (10, "BIOMEDICAL_VITAL"),
        (20, "VOIP_TOIP"),
        (40, "SOIGNANTS_DPI_VDI"),
        (60, "ADMINISTRATIF"),
        (70, "WIFI_INVITES"),
    ]
    naz_vlans = [
        (10, "BIOMEDICAL_VITAL"),
        (20, "VOIP_TOIP"),
        (40, "SOIGNANTS_DPI_VDI"),
        (70, "WIFI_INVITES"),
    ]

    # =========================================================================
    # 1. HÔPITAL SIMONE VEIL (SITE PRINCIPAL — 530 LITS, ≈ 2 500 AGENTS)
    # =========================================================================
    ce_sv_cfg = [
        "hostname CE-SIMONE-VEIL",
        "no ip domain-lookup",
        *common_qos_acls(),
        *common_qos_policies(),
        *build_vlan_subinterfaces(
            "GigabitEthernet0/0",
            10,
            [
                (10, "VLAN10_Biomedical_Vital_CS5"),
                (20, "VLAN20_VoIP_ToIP_EF"),
                (30, "VLAN30_Video_Telemed_AF41"),
                (40, "VLAN40_Soignants_DPI_VDI_AF31"),
                (50, "VLAN50_PACS_Videosurv_AF21"),
                (60, "VLAN60_Administratif_DF"),
                (70, "VLAN70_WiFi_Invites_CS1"),
                (100, "VLAN100_Datacenter_SV"),
            ],
        ),
        "interface GigabitEthernet0/1",
        " description WAN_MPLS_1Gbps_vers_PE-MPLS-1",
        " bandwidth 1000000",
        " ip address 172.16.1.1 255.255.255.252",
        " service-policy output PM-WAN-EGRESS",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/2",
        " description Acces_Internet_1Gbps_vers_FW-INTERNET",
        " bandwidth 1000000",
        " ip address 172.16.100.1 255.255.255.252",
        " service-policy output PM-WAN-EGRESS",
        " no shutdown",
        "exit",
        "router ospf 1",
        " router-id 1.1.1.1",
        " passive-interface default",
        " no passive-interface GigabitEthernet0/1",
        " no passive-interface GigabitEthernet0/2",
        " network 10.10.0.0 0.0.255.255 area 0",
        " network 172.16.1.0 0.0.0.3 area 0",
        " network 172.16.100.0 0.0.0.3 area 0",
        "exit",
    ]
    ce_sv = lab.add_device("2911", "CE-SIMONE-VEIL", x=540, y=330, ios_config=ce_sv_cfg)

    sw_core_sv = lab.add_device(
        "2960-24TT",
        "SW-CORE-SV",
        x=275,
        y=330,
        ios_config=build_switch_config(
            "SW-CORE-SV",
            sv_vlans,
            trunks=["GigabitEthernet0/1", "GigabitEthernet0/2", "FastEthernet0/1"],
            access_ports=[],
        ),
    )

    sw_dc_sv = lab.add_device(
        "2960-24TT",
        "SW-DC-SV",
        x=275,
        y=190,
        ios_config=build_switch_config(
            "SW-DC-SV",
            [(100, "DATACENTER")],
            trunks=["FastEthernet0/1"],
            access_ports=[
                ("FastEthernet0/2", 100, "SRV-TELEMETRIE_CS5"),
                ("FastEthernet0/3", 100, "SRV-TOIP-CME_EF"),
                ("FastEthernet0/4", 100, "SRV-DPI-VDI_AF31"),
                ("FastEthernet0/5", 100, "SRV-PACS_AF21"),
            ],
        ),
    )

    sw_acces_sv = lab.add_device(
        "2960-24TT",
        "SW-ACCES-SV",
        x=275,
        y=480,
        ios_config=build_switch_config(
            "SW-ACCES-SV",
            sv_vlans[:-1],
            trunks=["GigabitEthernet0/1"],
            access_ports=[
                ("FastEthernet0/1", 10, "SCOPE-SV_CS5"),
                ("FastEthernet0/2", 20, "VOIP-SV_EF"),
                ("FastEthernet0/3", 30, "VISIO-TELEXP-SV_AF41"),
                ("FastEthernet0/4", 40, "VDI-SOIGNANT-SV_AF31"),
                ("FastEthernet0/5", 50, "PACS-CAM-SV_AF21"),
                ("FastEthernet0/6", 60, "ADMIN-SV_DF"),
                ("FastEthernet0/7", 70, "WIFI-INVITE-SV_CS1"),
            ],
        ),
    )

    # Serveurs Datacenter Simone Veil (VLAN 100)
    srv_telem = lab.add_device("Server-PT", "SRV-TELEMETRIE", x=80, y=60, pc_ip=("10.10.100.10", "255.255.255.0", "10.10.100.1"))
    srv_toip = lab.add_device("Server-PT", "SRV-TOIP-CME", x=210, y=60, pc_ip=("10.10.100.20", "255.255.255.0", "10.10.100.1"))
    srv_dpi = lab.add_device("Server-PT", "SRV-DPI-VDI", x=340, y=60, pc_ip=("10.10.100.40", "255.255.255.0", "10.10.100.1"))
    srv_pacs = lab.add_device("Server-PT", "SRV-PACS", x=470, y=60, pc_ip=("10.10.100.50", "255.255.255.0", "10.10.100.1"))

    # Postes représentatifs par profil à Simone Veil (7 VLANs)
    pc_scope_sv = lab.add_device("PC-PT", "SCOPE-SV-CS5", x=40, y=640, pc_ip=("10.10.10.10", "255.255.255.0", "10.10.10.1"))
    pc_voip_sv = lab.add_device("PC-PT", "VOIP-SV-EF", x=145, y=640, pc_ip=("10.10.20.10", "255.255.255.0", "10.10.20.1"))
    pc_visio_sv = lab.add_device("PC-PT", "VISIO-SV-AF41", x=255, y=640, pc_ip=("10.10.30.10", "255.255.255.0", "10.10.30.1"))
    pc_vdi_sv = lab.add_device("PC-PT", "VDI-SV-AF31", x=370, y=640, pc_ip=("10.10.40.10", "255.255.255.0", "10.10.40.1"))
    pc_pacs_sv = lab.add_device("PC-PT", "PACS-SV-AF21", x=485, y=640, pc_ip=("10.10.50.10", "255.255.255.0", "10.10.50.1"))
    pc_admin_sv = lab.add_device("PC-PT", "ADMIN-SV-DF", x=595, y=640, pc_ip=("10.10.60.10", "255.255.255.0", "10.10.60.1"))
    pc_guest_sv = lab.add_device("PC-PT", "INVITE-SV-CS1", x=705, y=640, pc_ip=("10.10.70.10", "255.255.255.0", "10.10.70.1"))

    # Accès Internet / DMZ (1 Gb/s)
    fw_inet_cfg = [
        "hostname FW-INTERNET",
        "no ip domain-lookup",
        "interface GigabitEthernet0/0",
        " description Lien_vers_CE-SIMONE-VEIL_1Gbps",
        " bandwidth 1000000",
        " ip address 172.16.100.2 255.255.255.252",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/1",
        " description Sortie_Internet_Simulee",
        " bandwidth 1000000",
        " ip address 203.0.113.1 255.255.255.0",
        " no shutdown",
        "exit",
        "router ospf 1",
        " router-id 1.1.1.254",
        " passive-interface GigabitEthernet0/1",
        " network 172.16.100.0 0.0.0.3 area 0",
        " network 203.0.113.0 0.0.0.255 area 0",
        "exit",
    ]
    fw_inet = lab.add_device("2911", "FW-INTERNET", x=540, y=140, ios_config=fw_inet_cfg)
    srv_inet = lab.add_device("Server-PT", "SRV-INTERNET", x=730, y=140, pc_ip=("203.0.113.10", "255.255.255.0", "203.0.113.1"))

    # =========================================================================
    # 2. CŒUR OPÉRATEUR WAN MPLS (PE-MPLS-1 <-> PE-MPLS-2)
    # =========================================================================
    pe1_cfg = [
        "hostname PE-MPLS-1",
        "no ip domain-lookup",
        "interface GigabitEthernet0/0",
        " description WAN_1Gbps_vers_CE-SIMONE-VEIL",
        " bandwidth 1000000",
        " ip address 172.16.1.2 255.255.255.252",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/1",
        " description WAN_1Gbps_vers_CE-PRA",
        " bandwidth 1000000",
        " ip address 172.16.3.1 255.255.255.252",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/2",
        " description Backbone_MPLS_vers_PE-MPLS-2",
        " bandwidth 1000000",
        " ip address 172.16.2.1 255.255.255.252",
        " no shutdown",
        "exit",
        "router ospf 1",
        " router-id 10.255.0.1",
        " network 172.16.1.0 0.0.0.3 area 0",
        " network 172.16.2.0 0.0.0.3 area 0",
        " network 172.16.3.0 0.0.0.3 area 0",
        "exit",
    ]
    pe1 = lab.add_device("2911", "PE-MPLS-1", x=820, y=330, ios_config=pe1_cfg)

    pe2_cfg = [
        "hostname PE-MPLS-2",
        "no ip domain-lookup",
        "interface GigabitEthernet0/0",
        " description Backbone_MPLS_vers_PE-MPLS-1",
        " bandwidth 1000000",
        " ip address 172.16.2.2 255.255.255.252",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/1",
        " description WAN_200Mbps_vers_CE-COMTE-HENRI",
        " bandwidth 200000",
        " ip address 172.16.4.1 255.255.255.252",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/2",
        " description WAN_200Mbps_vers_CE-NAZARETH",
        " bandwidth 200000",
        " ip address 172.16.5.1 255.255.255.252",
        " no shutdown",
        "exit",
        "router ospf 1",
        " router-id 10.255.0.2",
        " network 172.16.2.0 0.0.0.3 area 0",
        " network 172.16.4.0 0.0.0.3 area 0",
        " network 172.16.5.0 0.0.0.3 area 0",
        "exit",
    ]
    pe2 = lab.add_device("2911", "PE-MPLS-2", x=1040, y=330, ios_config=pe2_cfg)

    # =========================================================================
    # 3. SITE ANNEXE 1 — RÉSIDENCE COMTE HENRI (152 LITS, WAN 200 Mb/s)
    # =========================================================================
    ce_ch_cfg = [
        "hostname CE-COMTE-HENRI",
        "no ip domain-lookup",
        *common_qos_acls(),
        *common_qos_policies(),
        "interface GigabitEthernet0/0",
        " description WAN_200Mbps_vers_PE-MPLS-2",
        " bandwidth 200000",
        " ip address 172.16.4.2 255.255.255.252",
        " service-policy output PM-WAN-EGRESS",
        " no shutdown",
        "exit",
        *build_vlan_subinterfaces(
            "GigabitEthernet0/1",
            20,
            [
                (10, "VLAN10_AppelMalade_Biomed_CS5"),
                (20, "VLAN20_VoIP_EF"),
                (40, "VLAN40_VDI_DPI_AF31"),
                (60, "VLAN60_Administratif_DF"),
                (70, "VLAN70_WiFi_Invites_CS1"),
            ],
        ),
        "router ospf 1",
        " router-id 2.2.2.2",
        " passive-interface default",
        " no passive-interface GigabitEthernet0/0",
        " network 10.20.0.0 0.0.255.255 area 0",
        " network 172.16.4.0 0.0.0.3 area 0",
        "exit",
    ]
    ce_ch = lab.add_device("2911", "CE-COMTE-HENRI", x=1270, y=160, ios_config=ce_ch_cfg)

    sw_ch = lab.add_device(
        "2960-24TT",
        "SW-COMTE-HENRI",
        x=1440,
        y=160,
        ios_config=build_switch_config(
            "SW-COMTE-HENRI",
            ch_vlans,
            trunks=["GigabitEthernet0/1"],
            access_ports=[
                ("FastEthernet0/1", 10, "APPEL-MALADE-CH_CS5"),
                ("FastEthernet0/2", 20, "VOIP-CH_EF"),
                ("FastEthernet0/3", 40, "VDI-DPI-CH_AF31"),
                ("FastEthernet0/4", 60, "ADMIN-CH_DF"),
                ("FastEthernet0/5", 70, "INVITE-CH_CS1"),
            ],
        ),
    )

    pc_appel_ch = lab.add_device("PC-PT", "APPEL-CH-CS5", x=1650, y=50, pc_ip=("10.20.10.10", "255.255.255.0", "10.20.10.1"))
    pc_voip_ch = lab.add_device("PC-PT", "VOIP-CH-EF", x=1650, y=125, pc_ip=("10.20.20.10", "255.255.255.0", "10.20.20.1"))
    pc_vdi_ch = lab.add_device("PC-PT", "VDI-CH-AF31", x=1650, y=200, pc_ip=("10.20.40.10", "255.255.255.0", "10.20.40.1"))
    pc_admin_ch = lab.add_device("PC-PT", "ADMIN-CH-DF", x=1650, y=275, pc_ip=("10.20.60.10", "255.255.255.0", "10.20.60.1"))
    pc_guest_ch = lab.add_device("PC-PT", "INVITE-CH-CS1", x=1650, y=350, pc_ip=("10.20.70.10", "255.255.255.0", "10.20.70.1"))

    # =========================================================================
    # 4. SITE ANNEXE 2 — EHPAD DE NAZARETH (293 LITS, WAN 200 Mb/s)
    # =========================================================================
    ce_naz_cfg = [
        "hostname CE-NAZARETH",
        "no ip domain-lookup",
        *common_qos_acls(),
        *common_qos_policies(),
        "interface GigabitEthernet0/0",
        " description WAN_200Mbps_vers_PE-MPLS-2",
        " bandwidth 200000",
        " ip address 172.16.5.2 255.255.255.252",
        " service-policy output PM-WAN-EGRESS",
        " no shutdown",
        "exit",
        *build_vlan_subinterfaces(
            "GigabitEthernet0/1",
            30,
            [
                (10, "VLAN10_Telemetrie_CS5"),
                (20, "VLAN20_VoIP_EF"),
                (40, "VLAN40_DPI_VDI_AF31"),
                (70, "VLAN70_WiFi_Invites_CS1"),
            ],
        ),
        "router ospf 1",
        " router-id 3.3.3.3",
        " passive-interface default",
        " no passive-interface GigabitEthernet0/0",
        " network 10.30.0.0 0.0.255.255 area 0",
        " network 172.16.5.0 0.0.0.3 area 0",
        "exit",
    ]
    ce_naz = lab.add_device("2911", "CE-NAZARETH", x=1270, y=490, ios_config=ce_naz_cfg)

    sw_naz = lab.add_device(
        "2960-24TT",
        "SW-NAZARETH",
        x=1440,
        y=490,
        ios_config=build_switch_config(
            "SW-NAZARETH",
            naz_vlans,
            trunks=["GigabitEthernet0/1"],
            access_ports=[
                ("FastEthernet0/1", 10, "TELEMETRIE-NAZ_CS5"),
                ("FastEthernet0/2", 20, "VOIP-NAZ_EF"),
                ("FastEthernet0/3", 40, "DPI-VDI-NAZ_AF31"),
                ("FastEthernet0/4", 70, "INVITE-NAZ_CS1"),
            ],
        ),
    )

    pc_telem_naz = lab.add_device("PC-PT", "TELEM-NAZ-CS5", x=1650, y=435, pc_ip=("10.30.10.10", "255.255.255.0", "10.30.10.1"))
    pc_voip_naz = lab.add_device("PC-PT", "VOIP-NAZ-EF", x=1650, y=510, pc_ip=("10.30.20.10", "255.255.255.0", "10.30.20.1"))
    pc_dpi_naz = lab.add_device("PC-PT", "DPI-NAZ-AF31", x=1650, y=585, pc_ip=("10.30.40.10", "255.255.255.0", "10.30.40.1"))
    pc_guest_naz = lab.add_device("PC-PT", "INVITE-NAZ-CS1", x=1650, y=660, pc_ip=("10.30.70.10", "255.255.255.0", "10.30.70.1"))

    # =========================================================================
    # 5. SITE DE SECOURS / PRA (SAUVEGARDES INTER-SITES — CS1, WAN 1 Gb/s)
    # =========================================================================
    ce_pra_cfg = [
        "hostname CE-PRA",
        "no ip domain-lookup",
        *common_qos_acls(),
        *common_qos_policies(),
        "interface GigabitEthernet0/0",
        " description WAN_1Gbps_vers_PE-MPLS-1",
        " bandwidth 1000000",
        " ip address 172.16.3.2 255.255.255.252",
        " service-policy output PM-WAN-EGRESS",
        " no shutdown",
        "exit",
        "interface GigabitEthernet0/1",
        " description LAN_PRA_Sauvegarde_CS1",
        " ip address 10.40.70.1 255.255.255.0",
        " service-policy input PM-MARK-INGRESS",
        " no shutdown",
        "exit",
        "router ospf 1",
        " router-id 4.4.4.4",
        " passive-interface GigabitEthernet0/1",
        " network 10.40.70.0 0.0.0.255 area 0",
        " network 172.16.3.0 0.0.0.3 area 0",
        "exit",
    ]
    ce_pra = lab.add_device("2911", "CE-PRA", x=820, y=510, ios_config=ce_pra_cfg)
    srv_backup = lab.add_device("Server-PT", "SRV-BACKUP-PRA", x=1020, y=510, pc_ip=("10.40.70.10", "255.255.255.0", "10.40.70.1"))

    # =========================================================================
    # 6. CÂBLAGE (droit Router<->Switch / Switch<->Host ; croisé sinon)
    # =========================================================================
    # Simone Veil
    link_straight(lab, ce_sv, "GigabitEthernet0/0", sw_core_sv, "GigabitEthernet0/1")
    link_cross(lab, sw_core_sv, "FastEthernet0/1", sw_dc_sv, "FastEthernet0/1")
    link_cross(lab, sw_core_sv, "GigabitEthernet0/2", sw_acces_sv, "GigabitEthernet0/1")

    link_straight(lab, sw_dc_sv, "FastEthernet0/2", srv_telem, "FastEthernet0")
    link_straight(lab, sw_dc_sv, "FastEthernet0/3", srv_toip, "FastEthernet0")
    link_straight(lab, sw_dc_sv, "FastEthernet0/4", srv_dpi, "FastEthernet0")
    link_straight(lab, sw_dc_sv, "FastEthernet0/5", srv_pacs, "FastEthernet0")

    link_straight(lab, sw_acces_sv, "FastEthernet0/1", pc_scope_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/2", pc_voip_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/3", pc_visio_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/4", pc_vdi_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/5", pc_pacs_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/6", pc_admin_sv, "FastEthernet0")
    link_straight(lab, sw_acces_sv, "FastEthernet0/7", pc_guest_sv, "FastEthernet0")

    # Sortie Internet
    link_cross(lab, ce_sv, "GigabitEthernet0/2", fw_inet, "GigabitEthernet0/0")
    link_cross(lab, fw_inet, "GigabitEthernet0/1", srv_inet, "FastEthernet0")

    # WAN MPLS
    link_cross(lab, ce_sv, "GigabitEthernet0/1", pe1, "GigabitEthernet0/0")
    link_cross(lab, pe1, "GigabitEthernet0/2", pe2, "GigabitEthernet0/0")
    link_cross(lab, pe1, "GigabitEthernet0/1", ce_pra, "GigabitEthernet0/0")
    link_cross(lab, pe2, "GigabitEthernet0/1", ce_ch, "GigabitEthernet0/0")
    link_cross(lab, pe2, "GigabitEthernet0/2", ce_naz, "GigabitEthernet0/0")

    # Résidence Comte Henri
    link_straight(lab, ce_ch, "GigabitEthernet0/1", sw_ch, "GigabitEthernet0/1")
    link_straight(lab, sw_ch, "FastEthernet0/1", pc_appel_ch, "FastEthernet0")
    link_straight(lab, sw_ch, "FastEthernet0/2", pc_voip_ch, "FastEthernet0")
    link_straight(lab, sw_ch, "FastEthernet0/3", pc_vdi_ch, "FastEthernet0")
    link_straight(lab, sw_ch, "FastEthernet0/4", pc_admin_ch, "FastEthernet0")
    link_straight(lab, sw_ch, "FastEthernet0/5", pc_guest_ch, "FastEthernet0")

    # EHPAD de Nazareth
    link_straight(lab, ce_naz, "GigabitEthernet0/1", sw_naz, "GigabitEthernet0/1")
    link_straight(lab, sw_naz, "FastEthernet0/1", pc_telem_naz, "FastEthernet0")
    link_straight(lab, sw_naz, "FastEthernet0/2", pc_voip_naz, "FastEthernet0")
    link_straight(lab, sw_naz, "FastEthernet0/3", pc_dpi_naz, "FastEthernet0")
    link_straight(lab, sw_naz, "FastEthernet0/4", pc_guest_naz, "FastEthernet0")

    # PRA
    link_cross(lab, ce_pra, "GigabitEthernet0/1", srv_backup, "FastEthernet0")

    lab.save(output_path)
    print(f"Topologie générée avec succès : {output_path} ({os.path.getsize(output_path):,} octets)")


if __name__ == "__main__":
    build_topology()
