SELECT assigned_order.id AS work_order_id, assigned_order.status,
       ST_AsGeoJSON(work_area.geometry)::jsonb AS aoi,
       sketch.default_state_id AS sketch_default_state_id, sketch.sketch_content,
       CASE WHEN sketch.id IS NOT NULL THEN jsonb_build_object(
         'id', sketch.id, 'revision', sketch.revision, 'feature_id', sketch.feature_id,
         'vertex_index', sketch.vertex_index, 'srid', ST_SRID(sketch.target),
         'target', jsonb_build_array(ST_X(sketch.target), ST_Y(sketch.target))) END AS sketch
FROM work_order.work_orders assigned_order
JOIN work_order.aois work_area ON work_area.id = assigned_order.aoi_id
LEFT JOIN LATERAL (
    SELECT id, default_state_id, feature_id, revision, vertex_index, target,
           CASE WHEN CAST(:sketch_id AS uuid) IS NOT NULL THEN content END AS sketch_content
    FROM work_order.work_order_sketches WHERE work_order_id = assigned_order.id
      AND (CAST(:sketch_id AS uuid) IS NULL OR (id = :sketch_id AND revision = :sketch_revision))
    ORDER BY revision DESC, id LIMIT 1
) sketch ON true
WHERE assigned_order.id = :work_order_id AND assigned_order.assignee_user_id = :assignee_user_id
