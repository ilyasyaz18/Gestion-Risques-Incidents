const barCanvas = document.getElementById("barChart");

if (barCanvas) {

    new Chart(barCanvas, {

        type: "bar",

        data: {

            labels: categories,

            datasets: [{

                label: "Nombre de risques",

                data: nombresCategories,

                backgroundColor: [
                    "#3498db",
                    "#2ecc71",
                    "#f39c12",
                    "#9b59b6",
                    "#e74c3c"
                ],

                borderWidth: 1

            }]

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

            }

        }

    });

}



const pieCanvas = document.getElementById("pieChart");

if (pieCanvas) {

    new Chart(pieCanvas, {

        type: "pie",

        data: {

            labels: statuts,

            datasets: [{

                data: nombresStatuts,

                backgroundColor: [
                    "#e74c3c",
                    "#f39c12",
                    "#3498db",
                    "#2ecc71",
                    "#9b59b6"
                ],

                borderWidth: 1

            }]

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

                    formatter: function(value, context) {

                        const data =
                            context.chart.data.datasets[0].data;

                        const total =
                            data.reduce(
                                (a, b) => a + b,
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

        plugins: [ChartDataLabels]

    });

}