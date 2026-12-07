package tn.esprit.backend;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.annotation.Transactional;
import tn.esprit.backend.entity.Entreprise;
import tn.esprit.backend.entity.Equipe;
import tn.esprit.backend.entity.Projet;
import tn.esprit.backend.service.IEntrepriseService;
import tn.esprit.backend.service.IEquipeService;
import tn.esprit.backend.service.IProjetService;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
@ActiveProfiles("test")
@Transactional
class EntrepriseServiceTests {
    @Autowired IEntrepriseService entreprises;
    @Autowired IEquipeService equipes;
    @Autowired IProjetService projets;

    @Test
    void entrepriseCrudPersistsChanges() {
        Entreprise entreprise = new Entreprise();
        entreprise.setNom("Entreprise CI");
        entreprise.setAdresse("Tunis");
        Entreprise saved = entreprises.addEntreprise(entreprise);
        assertThat(saved.getId()).isNotNull();
        assertThat(entreprises.getEntrepriseById(saved.getId()).getNom()).isEqualTo("Entreprise CI");
        saved.setAdresse("Ariana");
        entreprises.updateEntreprise(saved);
        assertThat(entreprises.getEntrepriseById(saved.getId()).getAdresse()).isEqualTo("Ariana");
        assertThat(entreprises.getAllEntreprises()).extracting(Entreprise::getId).contains(saved.getId());
        entreprises.deleteEntreprise(saved.getId());
        assertThat(entreprises.getEntrepriseById(saved.getId())).isNull();
    }

    @Test
    void equipeCanBeAssignedToEntrepriseAndProjet() {
        Entreprise entreprise = new Entreprise();
        entreprise.setNom("ESPRIT CI");
        entreprise = entreprises.addEntreprise(entreprise);
        Equipe equipe = new Equipe();
        equipe.setNom("DevOps");
        equipe.setSpecialite("CI/CD");
        equipe = equipes.addEquipe(equipe);
        Projet projet = new Projet();
        projet.setSujet("Pipeline Jenkins");
        projet = projets.addProjet(projet);
        equipes.assignEquipeToEntreprise(equipe.getId(), entreprise.getId());
        equipes.assignEquipeToProjet(equipe.getId(), projet.getId());
        Equipe saved = equipes.getEquipeById(equipe.getId());
        assertThat(saved.getEntreprise().getId()).isEqualTo(entreprise.getId());
        assertThat(saved.getProjets()).extracting(Projet::getId).contains(projet.getId());
    }
}
