Emplacement des images à insérer avant la compilation finale du rapport LaTeX :

1. topologie_packet_tracer.png
   - Capture de la topologie complète (projet QoS.pkt dans Cisco Packet Tracer 9.2.0)
   - Utilisée dans : latex-files/chap3_maquette_etude_cas.tex (Figure "fig:capture_pt")
   - Décommentez la ligne \includegraphics et supprimez le bloc tikzpicture placeholder.

2. courbes_simulation_qos.png
   - Graphiques issus de la simulation Python comparative (FIFO vs DiffServ : délai, gigue, perte)
   - Utilisée dans : latex-files/chap3_maquette_etude_cas.tex (Figure "fig:courbes_python")
   - Décommentez la ligne \includegraphics et supprimez le bloc tikzpicture placeholder.
