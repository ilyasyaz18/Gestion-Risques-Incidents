// ==========================================================
// STATISTIQUES S2M
// Fichier : static/statistiques.js
// Les données viennent de statistiques.html
// ==========================================================


// ==========================================================
// 1. RÉCUPÉRATION DES DONNÉES ENVOYÉES PAR FLASK
// ==========================================================

const dataElement = document.getElementById("statistiques-data");


// Vérifier que l'élément existe
if (!dataElement) {

    console.error(
        "Erreur : l'élément statistiques-data est introuvable dans statistiques.html"
    );

} else {

    let statistiquesData;

    try {

        statistiquesData = JSON.parse(dataElement.textContent);

        console.log(
            "Données statistiques récupérées :",
            statistiquesData
        );

    } catch (error) {

        console.error(
            "Erreur lors de la lecture des données statistiques :",
            error
        );

    }


    // ======================================================
    // Vérifier que les données existent
    // ======================================================

    if (statistiquesData) {


        // ==================================================
        // 2. GRAPHIQUE : RISQUES PAR CATÉGORIE
        // ==================================================

        const barCanvas =
            document.getElementById("barChart");


        if (barCanvas) {

            const risquesParCategorie =
                statistiquesData.risquesParCategorie || [];


            const categories =
                risquesParCategorie.map(function(item) {

                    return item.categorie;

                });


            const nombres =
                risquesParCategorie.map(function(item) {

                    return Number(item.nombre);

                });


            new Chart(barCanvas, {

                type: "bar",

                data: {

                    labels: categories,

                    datasets: [

                        {

                            label: "Nombre de risques",

                            data: nombres,

                            backgroundColor: [

                                "#3498db",
                                "#2ecc71",
                                "#f39c12",
                                "#9b59b6",
                                "#e74c3c",
                                "#1abc9c",
                                "#34495e",
                                "#16a085",
                                "#d35400",
                                "#8e44ad"

                            ],

                            borderWidth: 1

                        }

                    ]

                },


                options: {

                    responsive: true,

                    maintainAspectRatio: false,


                    scales: {

                        y: {

                            beginAtZero: true,

                            ticks: {

                                precision: 0

                            }

                        }

                    },


                    plugins: {

                        legend: {

                            display: true

                        }

                    }

                }

            });

        }


        // ==================================================
        // 3. GRAPHIQUE : STATUT DES RISQUES
        // ==================================================

        const pieCanvas =
            document.getElementById("pieChart");


        if (pieCanvas) {

            const risquesParStatut =
                statistiquesData.risquesParStatut || [];


            const statuts =
                risquesParStatut.map(function(item) {

                    return item.statut;

                });


            const nombresStatuts =
                risquesParStatut.map(function(item) {

                    return Number(item.nombre);

                });


            new Chart(pieCanvas, {

                type: "pie",

                data: {

                    labels: statuts,

                    datasets: [

                        {

                            label: "Nombre de risques",

                            data: nombresStatuts,

                            backgroundColor: [

                                "#e74c3c",
                                "#f39c12",
                                "#3498db",
                                "#2ecc71",
                                "#9b59b6"

                            ],

                            borderWidth: 1

                        }

                    ]

                },


                options: {

                    responsive: true,

                    maintainAspectRatio: false,


                    plugins: {

                        legend: {

                            position: "bottom"

                        },


                        datalabels: {

                            color: "#ffffff",

                            font: {

                                weight: "bold",

                                size: 16

                            },


                            formatter:
                                function(value, context) {


                                    const data =
                                        context.chart
                                            .data
                                            .datasets[0]
                                            .data;


                                    const total =
                                        data.reduce(

                                            function(
                                                somme,
                                                nombre
                                            ) {

                                                return somme + nombre;

                                            },

                                            0

                                        );


                                    if (total === 0) {

                                        return "0%";

                                    }


                                    return (

                                        (value / total) * 100

                                    ).toFixed(1) + "%";

                                }

                        }

                    }

                },


                plugins: [

                    ChartDataLabels

                ]

            });

        }


        // ==================================================
        // 4. GRAPHIQUE : INCIDENTS PAR MOIS
        // ==================================================

        const lineCanvas =
            document.getElementById("lineChart");


        if (lineCanvas) {

            const incidentsParMois =
                statistiquesData.incidentsParMois || [];


            const nomsMois = [

                "Jan",

                "Fév",

                "Mar",

                "Avr",

                "Mai",

                "Juin",

                "Juil",

                "Août",

                "Sep",

                "Oct",

                "Nov",

                "Déc"

            ];


            const mois =
                incidentsParMois.map(function(item) {

                    return Number(item.mois);

                });


            const nombresIncidents =
                incidentsParMois.map(function(item) {

                    return Number(item.nombre);

                });


            const labelsMois =
                mois.map(function(numeroMois) {

                    return nomsMois[numeroMois - 1];

                });


            new Chart(lineCanvas, {

                type: "line",

                data: {

                    labels: labelsMois,

                    datasets: [

                        {

                            label: "Nombre d'incidents",

                            data: nombresIncidents,

                            borderColor: "#3498db",

                            backgroundColor:
                                "rgba(52, 152, 219, 0.2)",

                            borderWidth: 3,

                            fill: true,

                            tension: 0.4,

                            pointRadius: 5,

                            pointHoverRadius: 7

                        }

                    ]

                },


                options: {

                    responsive: true,

                    maintainAspectRatio: false,


                    scales: {

                        y: {

                            beginAtZero: true,

                            ticks: {

                                precision: 0

                            }

                        }

                    },


                    plugins: {

                        legend: {

                            display: true

                        }

                    }

                }

            });

        }


        // ==================================================
        // 5. GRAPHIQUE : CRITICITÉ DES RISQUES
        // ==================================================

        const doughnutCanvas =
            document.getElementById("doughnutChart");


        if (doughnutCanvas) {

            const risquesParCriticite =
                statistiquesData.risquesParCriticite || [];


            const criticites =
                risquesParCriticite.map(function(item) {

                    return "Criticité " + item.criticite;

                });


            const nombresCriticites =
                risquesParCriticite.map(function(item) {

                    return Number(item.nombre);

                });


            new Chart(doughnutCanvas, {

                type: "doughnut",

                data: {

                    labels: criticites,

                    datasets: [

                        {

                            label: "Nombre de risques",

                            data: nombresCriticites,

                            backgroundColor: [

                                "#2ecc71",
                                "#f1c40f",
                                "#e67e22",
                                "#e74c3c",
                                "#8e44ad"

                            ],

                            borderWidth: 1

                        }

                    ]

                },


                options: {

                    responsive: true,

                    maintainAspectRatio: false,

                    cutout: "60%",


                    plugins: {

                        legend: {

                            position: "bottom"

                        },


                        datalabels: {

                            color: "#ffffff",

                            font: {

                                weight: "bold",

                                size: 16

                            },


                            formatter:
                                function(value, context) {


                                    const data =
                                        context.chart
                                            .data
                                            .datasets[0]
                                            .data;


                                    const total =
                                        data.reduce(

                                            function(
                                                somme,
                                                nombre
                                            ) {

                                                return somme + nombre;

                                            },

                                            0

                                        );


                                    if (total === 0) {

                                        return "0%";

                                    }


                                    return (

                                        (value / total) * 100

                                    ).toFixed(1) + "%";

                                }

                        }

                    }

                },


                plugins: [

                    ChartDataLabels

                ]

            });

        }


    }

}