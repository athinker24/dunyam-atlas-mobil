#!/bin/sh
# Gerçek Dünya atlasının ham verilerini indirir (git'e girmez; ~4 GB).
#   GERCEK_HAM=/bir/klasor sh gercek/uret/indir.sh
set -eu
H="${GERCEK_HAM:-$(dirname "$0")/../_ham}"; mkdir -p "$H"; cd "$H"
# NOAA sunucusu büyük dosyada bağlantıyı kesebiliyor: kaldığı yerden sürdürülür
dl(){ for i in 1 2 3 4 5 6 7 8; do curl -sL -C - --fail -o "$2" "$1" && return 0; sleep 5; done; return 1; }
dl https://www.ngdc.noaa.gov/thredds/fileServer/global/ETOPO2022/30s/30s_surface_elev_netcdf/ETOPO_2022_v1_30s_N90W180_surface.nc etopo30s.nc
dl https://www.ngdc.noaa.gov/thredds/fileServer/global/ETOPO2022/60s/60s_surface_elev_netcdf/ETOPO_2022_v1_60s_N90W180_surface.nc etopo60s.nc
dl https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_2.5m_prec.zip wc_prec.zip
dl https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_2.5m_tavg.zip wc_tavg.zip
mkdir -p wc && unzip -o -q wc_prec.zip -d wc && unzip -o -q wc_tavg.zip -d wc
for f in uwnd.10m.mon.ltm.1991-2020.nc vwnd.10m.mon.ltm.1991-2020.nc; do
  dl https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis.derived/surface_gauss/$f $f; done
dl https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/sst.mon.ltm.1991-2020.nc sst.nc
dl https://downloads.psl.noaa.gov/Datasets/noaa.oisst.v2.highres/icec.mon.ltm.1991-2020.nc icec.nc
dl "https://erddap.aoml.noaa.gov/gdp/erddap/griddap/drifter_monthlymeans.nc?U%5B(0):1:(11)%5D%5B(-179.875):1:(179.875)%5D%5B(-72.875):1:(84.875)%5D,V%5B(0):1:(11)%5D%5B(-179.875):1:(179.875)%5D%5B(-72.875):1:(84.875)%5D" drifter.nc
for f in physical/ne_10m_glaciated_areas physical/ne_10m_rivers_lake_centerlines physical/ne_10m_lakes physical/ne_10m_land physical/ne_10m_antarctic_ice_shelves_polys cultural/ne_10m_admin_0_countries cultural/ne_10m_populated_places cultural/ne_10m_admin_1_states_provinces cultural/ne_10m_admin_1_states_provinces_lines cultural/ne_10m_admin_0_boundary_lines_land cultural/ne_10m_admin_0_boundary_lines_disputed_areas physical/ne_10m_geography_regions_points physical/ne_10m_geography_regions_elevation_points physical/ne_10m_geography_regions_polys physical/ne_10m_geography_marine_polys; do
  dl https://naciscdn.org/naturalearth/10m/$f.zip "$(basename $f).zip"; done
dl https://data.source.coop/tge-labs/admin-boundaries/geoBoundaries/geoBoundariesCGAZ_ADM2.parquet gb_ADM2.parquet
dl https://download.geonames.org/export/dump/cities15000.zip cities15000.zip
# yaşanabilirlik girdileri
dl https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/HWSD/HWSD2_RASTER.zip HWSD2_RASTER.zip
dl https://s3.eu-west-1.amazonaws.com/data.gaezdev.aws.fao.org/HWSD/HWSD2_DB.zip HWSD2_DB.zip
mkdir -p hwsd && unzip -o -q HWSD2_RASTER.zip -d hwsd && unzip -o -q HWSD2_DB.zip -d hwsd
(cd hwsd && mdb-export HWSD2.mdb HWSD2_SMU > smu.csv)      # mdbtools
dl https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_shp.zip HydroRIVERS.zip
dl https://raw.githubusercontent.com/fraxen/tectonicplates/master/GeoJSON/PB2002_steps.json PB2002_steps.json
dl "https://webservices.volcano.si.edu/geoserver/GVP-VOTW/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=GVP-VOTW:Smithsonian_VOTW_Holocene_Volcanoes&outputFormat=application/json" volkan.json
# Beck vd. 2023 Köppen-Geiger (figshare 21789074): koppen_geiger_tif.zip içinden
# 1991_2020/koppen_geiger_0p00833333.tif bu klasöre konur
echo "Beck haritası: https://figshare.com/articles/dataset/21789074 (koppen_geiger_tif.zip) -> $H/koppen_geiger_0p00833333.tif"
