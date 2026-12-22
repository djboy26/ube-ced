c=$1; [ -s fig/$c.ok ] && exit
# Eurostat, FIGARO industry by industry, 2023. One file per country of use; run in a folder that holds fig/.
for i in 1 2 3; do code=$(curl -s -m 300 -o fig/$c.csv -w "%{http_code}" "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/NAIO_10_FCP_II4/A...$c.MIO_EUR./?format=SDMX-CSV&startPeriod=2023&endPeriod=2023"); [ "$code" = 200 ] && { echo 1 > fig/$c.ok; echo $c ok; exit; }; sleep 5; done; echo $c FAIL $code
