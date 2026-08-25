// ==========================================================
// GRAPHIQUE ADMINISTRATION S2M
// ==========================================================

// Vérifier que les données existent
if (typeof administrationData !== "undefined") {

    // Récupérer le canvas
    const adminChart = document.getElementById("adminChart");

    // Vérifier que le canvas existe
    if (adminChart) {

        // ==================================================
        // GRAPHIQUE EN ANNEAU
        // ==================================================

        new Chart(adminChart, {

            type: "doughnut",

            data: {

                labels: [
                    "Utilisateurs",
                    "Risques",
                    "Incidents",
                    "Plans d'action"
                ],

                datasets: [{

                    label: "Statistiques",

                    data: [
                        administrationData.utilisateurs,
                        administrationData.risques,
                        administrationData.incidents,
                        administrationData.plans
                    ],

                    backgroundColor: [
                        "#3498db",
                        "#e74c3c",
                        "#f39c12",
                        "#2ecc71"
                    ],

                    borderWidth: 2,

                    borderColor: "#ffffff"
                }]

            },

            options: {

                responsive: true,

                maintainAspectRatio: false,

                cutout: "60%",

                plugins: {

                    // ==============================
                    // Légende
                    // ==============================

                    legend: {

                        position: "bottom",

                        labels: {

                            padding: 20,

                            font: {

                                size: 14

                            }

                        }

                    },

                    // ==============================
                    // Pourcentages
                    // ==============================

                    datalabels: {

                        color: "#ffffff",

                        font: {

                            weight: "bold",

                            size: 16

                        },

                        formatter: function(value, context) {

                            // Récupérer toutes les données
                            const data =
                                context.chart.data.datasets[0].data;

                            // Calculer le total
                            const total =
                                data.reduce(function(a, b) {

                                    return a + b;

                                }, 0);

                            // Éviter division par zéro
                            if (total === 0) {

                                return "0%";

                            }

                            // Calcul du pourcentage
                            return (
                                (value / total) * 100
                            ).toFixed(1) + "%";

                        }

                    }

                }

            },

            // Plugin pour afficher les pourcentages
            plugins: [ChartDataLabels]

        });

    }

}