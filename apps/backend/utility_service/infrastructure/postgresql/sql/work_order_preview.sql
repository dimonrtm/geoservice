WITH pinned_snapshot AS (
    SELECT default_state.id AS default_state_id, default_state.base_network_revision,
           ST_SetSRID(ST_GeomFromGeoJSON(:work_area_geojson), 4326) AS work_area_geometry
    FROM utility_network.default_states default_state
    WHERE default_state.work_order_id = :work_order_id AND default_state.status = 'active'
), work_area_features AS MATERIALIZED (
    SELECT feature.*
    FROM pinned_snapshot JOIN utility_network.default_state_features feature
      ON feature.default_state_id = pinned_snapshot.default_state_id
     AND ST_Intersects(pinned_snapshot.work_area_geometry, feature.geometry)
)
SELECT pinned_snapshot.default_state_id, pinned_snapshot.base_network_revision,
       (SELECT jsonb_build_object('type', 'FeatureCollection', 'features', COALESCE(jsonb_agg(
           jsonb_build_object('type', 'Feature', 'id', feature.feature_id,
               'geometry', ST_AsGeoJSON(feature.geometry)::jsonb,
               'properties', feature.properties || jsonb_build_object(
                   'assetCode', feature.asset_code, 'featureType', feature.feature_type))
           ORDER BY feature.asset_code), '[]'::jsonb)) FROM work_area_features feature) AS features,
       (SELECT COALESCE(jsonb_agg(jsonb_build_object('id', association.association_id,
            'from_feature_id', association.from_feature_id, 'to_feature_id', association.to_feature_id,
            'association_type', association.association_type, 'version', association.network_version)
            ORDER BY association.association_id), '[]'::jsonb)
        FROM utility_network.default_state_associations association
        JOIN work_area_features from_feature ON from_feature.feature_id = association.from_feature_id
        JOIN work_area_features to_feature ON to_feature.feature_id = association.to_feature_id
        WHERE association.default_state_id = pinned_snapshot.default_state_id) AS associations
FROM pinned_snapshot
