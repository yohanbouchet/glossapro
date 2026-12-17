-- Fichier : app/database/schema.sql
-- Rôle : décrit la table du service. Le fichier peut être rejoué sans
--        risque : « IF NOT EXISTS » ne touche pas une table existante.
-- Utilisé par : infrastructure/playbooks/deploy.yml, avant chaque version.
--
-- Règle : une modification reste compatible avec la version précédente du
-- service. On ajoute d'abord, on supprime dans une version suivante. Sans
-- cela, le rollback remettrait un programme qui ne comprend plus la base.

CREATE TABLE IF NOT EXISTS translations (
    source_lang char(2) NOT NULL,
    target_lang char(2) NOT NULL,
    source_text varchar(500) NOT NULL,
    translated_text varchar(500) NOT NULL,
    PRIMARY KEY (source_lang, target_lang, source_text)
);
