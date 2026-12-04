const DOMAIN = "automower_ble_plus";
const WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"];
const DAY_SECONDS = 86400;
const DRAFT_LIFETIME_MS = 3 * DAY_SECONDS * 1000;
const MOWING_PROGRESS_INTERVAL_MS = 20_000;
const LINE_TYPES = new Set(["transport_path", "poi_path", "charging_station"]);
const COLORS = {
  work_area: "#287750",
  stay_out_zone: "#b14b52",
  rewilding_zone: "#b14b52",
  island: "#b14b52",
  transport_area: "#386583",
  transport_path: "#386583",
  poi_path: "#147d83",
  charging_station: "#997015",
  unknown: "#727b81",
};
const COPY = {
  en: {
    title: "Automower maps", mower: "Mower", map: "Map", site: "Installation",
    zones: "AIM zones", generated: "Generated lawn", reload: "Reload",
    features: "Map features", unselected: "Select a feature", empty: "No features in this map.",
    loading: "Reading the map over Bluetooth…", discovering: "Looking for mowers…",
    noMowers: "No mower with a compatible map is available.", saved: "Saved on the mower.",
    unavailable: "The mower has no map of this type yet.", failed: "The mower did not confirm the request.",
    add: "Add feature", type: "Feature type", name: "Name", width: "Width (mm)",
    resumeLater: "Resume later", resumeDraft: "Resume draft", discardDraft: "Discard draft",
    draftSaved: "Draft saved for three days.", draftDiscarded: "Draft discarded.",
    draftStale: "The map has changed since this draft was saved. Discard the draft to start again.",
    draftExpired: "The saved draft has expired.", draftChanged: "The saved draft changed in another session.",
    draftStorageError: "Home Assistant could not update the saved draft.",
    enabled: "Enabled", geometry: "Edit outline", settings: "Edit settings", remove: "Delete",
    fullDay: "Allow mowing all day, every day",
    scheduleSaved: "Area created and its all-day schedule saved.",
    scheduleUnconfirmed: "Area created. Check its schedule in Calendar before trying again.",
    schedule: "Schedule", addInterval: "Add interval", removeInterval: "Remove interval",
    emptySchedule: "This area has no scheduled intervals.", noWeekdays: "Choose at least one day for every interval.",
    scheduleStart: "Start", scheduleEnd: "End",
    scheduleHint: "Times follow the mower's time zone. Identical start and end times make a 24-hour interval.",
    scheduleDays: ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
    mowingSettings: "Mowing settings", mowingSetting: "Setting", mowingValue: "Value",
    mowUntilComplete: "Mow area until complete", mowingRequested: "Mowing requested for this area.",
    mowSecondary: "Mow secondary area", startMowing: "Start mowing",
    mowDuration: "Mowing duration", hours: "hours",
    mowingProgress: "Mowing progress", progressUnavailable: "Mowing progress unavailable",
    resetStripePoint: "Reset reference point",
    mowingHistory: "Times reported by the mower",
    mowingHistoryLabels: {
      last_completed_epoch_seconds: "Last completed cut",
      last_abandoned_epoch_seconds: "Last interrupted cut",
      last_scheduled_start_epoch_seconds: "Last scheduled start",
    },
    resetProgress: "Reset progress", resetProgressDetail: "The next systematic cut in this area will start from zero.",
    progressReset: "Mowing progress reset.",
    noTransport: "No transport path to this area",
    moveToSecondary: "Place the mower inside this area before starting. Return it to the charging station when mowing ends.",
    secondaryUntilBattery: "The mower will cut until the battery runs low.",
    mowingEmpty: "This work area has no adjustable mowing settings.", useMowerSetting: "Use mower setting for",
    off: "Off", on: "On", level: "level 1–9",
    mowingLabels: {
      area_name: "Work area name",
      area_enabled: "Work area enabled",
      mowing_pattern: "Mowing pattern type", mowing_pattern_preset: "Mowing pattern",
      parallel: "Parallel", checkerboard: "Checkerboard", triangle: "Triangle", custom: "Custom direction shift",
      orientation: "Mowing direction", orientation_shift: "Direction shift",
      boundary_mowing: "Perimeter mowing", cutting_height: "Cutting height", priority: "Priority",
      fixed_boundary: "Fixed boundary", raise_height_on_turn: "Raise cutting height on turns",
      mowing_overlap: "Mowing overlap", stay_out_mowing_priority: "Mowing around stay-out zones",
      stripe_width: "Stripe width", stripe_track_shift: "Shift stripe tracks",
      stripe_reference_point: "Stripe reference point",
      flip_stripe_direction: "Flip direction after half a rotation",
      mirror_stripe_direction: "Mirror stripe direction", lines_per_stripe: "Lines per stripe",
      with_outer_boundary: "With the outer boundary", on_arrival: "On arrival", disabled: "Skip mowing around zones",
      vision_positioning: "Vision-assisted positioning", daylight_only: "Mow in daylight only",
      boundary_edge_detection: "Boundary edge detection", obstacle_avoidance: "Obstacle avoidance",
      obstacle_avoidance_at_boundary: "Obstacle avoidance near boundary", vision_obstacle_profile: "Obstacle profile",
      random: "Random", systematic: "Systematic", striping: "Striping", lowest: "Lowest", low: "Low", medium: "Medium",
      high: "High", highest: "Highest", default_pro: "Default", risk_objects_only: "Risk objects only",
      residential_garden: "Residential garden",
    },
    save: "Save", cancel: "Cancel", close: "Close", fit: "Fit map", zoomIn: "Zoom in", zoomOut: "Zoom out",
    point: "Point", addPoint: "Add point", removePoint: "Remove point",
    undoPoint: "Undo point change", redoPoint: "Redo point change",
    usePosition: "Use mower position", points: "Points (mm)", metre: "m",
    mapDrive: "Drive to a waypoint", waypointAdded: "Mower position added.",
    waypointExists: "A waypoint already uses this position.",
    canvas: "Map of the mower installation", draw: "Click to add a point or drag a point to move it.",
    drawRewilding: "Drag inside the zone to move it. Drag a point to reshape it.",
    active: "Mower position", pick: "Select a feature on the map or in the list.",
    deleteTitle: "Delete this feature?", deleteArea: "Linked mowing missions will also be removed.",
    reviewDocking: "Review docking point", dockingPreview: "New docking point",
    dockingReview: "Paths to update: {count}. Check that the new segments are clear before saving.",
    dockingReviewStation: "Check the station and docking point before saving the installation map.",
    dockingUnchanged: "The map already uses the new docking point.",
    work_area: "Work area", stay_out_zone: "Stay-out zone", rewilding_zone: "Rewilding zone",
    island: "Island", transport_area: "Transport area", transport_path: "Transport path",
    poi_path: "Point-of-interest path", charging_station: "Charging station", unknown: "Map feature",
  },
  es: {
    title: "Mapas Automower", mower: "Cortacésped", map: "Mapa", site: "Instalación",
    zones: "Zonas AIM", generated: "Césped generado", reload: "Recargar",
    features: "Elementos del mapa", unselected: "Selecciona un elemento",
    empty: "Este mapa está vacío.", loading: "Leyendo el mapa por Bluetooth…",
    discovering: "Buscando cortacéspedes…", noMowers: "No hay cortacéspedes con mapas compatibles.",
    saved: "Guardado en el cortacésped.", unavailable: "El cortacésped todavía no tiene este mapa.",
    failed: "El cortacésped no ha confirmado la solicitud.", add: "Añadir elemento",
    resumeLater: "Continuar más tarde", resumeDraft: "Retomar borrador", discardDraft: "Descartar borrador",
    draftSaved: "Borrador guardado durante tres días.", draftDiscarded: "Borrador descartado.",
    draftStale: "El mapa ha cambiado desde que guardaste el borrador. Descártalo para empezar de nuevo.",
    draftExpired: "El borrador guardado ha caducado.", draftChanged: "El borrador guardado ha cambiado en otra sesión.",
    draftStorageError: "Home Assistant no ha podido actualizar el borrador guardado.",
    type: "Tipo de elemento", name: "Nombre", width: "Anchura (mm)", enabled: "Activado",
    geometry: "Editar contorno", settings: "Editar ajustes", remove: "Eliminar",
    fullDay: "Permitir el corte a cualquier hora, todos los días",
    scheduleSaved: "Área creada y horario de día completo guardado.",
    scheduleUnconfirmed: "Área creada. Comprueba su horario en Calendario antes de volver a intentarlo.",
    schedule: "Horario", addInterval: "Añadir franja", removeInterval: "Quitar franja",
    emptySchedule: "Esta área no tiene franjas programadas.", noWeekdays: "Elige al menos un día en cada franja.",
    scheduleStart: "Inicio", scheduleEnd: "Fin",
    scheduleHint: "Se usa la zona horaria del cortacésped. Si el inicio y el fin coinciden, la franja dura 24 horas.",
    scheduleDays: ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"],
    mowingSettings: "Ajustes de corte", mowingSetting: "Ajuste", mowingValue: "Valor",
    mowUntilComplete: "Segar el área hasta completarla", mowingRequested: "Se ha solicitado el corte de esta área.",
    mowSecondary: "Segar área secundaria", startMowing: "Empezar a segar",
    mowDuration: "Duración del corte", hours: "horas",
    mowingProgress: "Progreso del corte", progressUnavailable: "Progreso del corte no disponible",
    resetStripePoint: "Restablecer punto de referencia",
    mowingHistory: "Horas registradas por el cortacésped",
    mowingHistoryLabels: {
      last_completed_epoch_seconds: "Último corte completado",
      last_abandoned_epoch_seconds: "Último corte interrumpido",
      last_scheduled_start_epoch_seconds: "Último arranque programado",
    },
    resetProgress: "Reiniciar progreso", resetProgressDetail: "El próximo corte sistemático de esta área empezará desde cero.",
    progressReset: "Progreso del corte reiniciado.",
    noTransport: "El área no tiene camino de transporte",
    moveToSecondary: "Coloca el cortacésped dentro del área antes de empezar. Llévalo de vuelta a la estación de carga cuando termine.",
    secondaryUntilBattery: "El cortacésped segará hasta que quede poca batería.",
    mowingEmpty: "Esta área no tiene ajustes de corte editables.", useMowerSetting: "Usar el ajuste general para",
    off: "Desactivado", on: "Activado", level: "nivel 1–9",
    mowingLabels: {
      area_name: "Nombre del área de trabajo",
      area_enabled: "Área de trabajo activa",
      mowing_pattern: "Tipo de patrón de corte", mowing_pattern_preset: "Patrón de corte",
      parallel: "Paralelo", checkerboard: "Cuadrícula", triangle: "Triángulo", custom: "Variación de dirección personalizada",
      orientation: "Dirección de corte", orientation_shift: "Variación de dirección",
      boundary_mowing: "Corte del perímetro", cutting_height: "Altura de corte", priority: "Prioridad",
      fixed_boundary: "Límite fijo", raise_height_on_turn: "Elevar la altura de corte al girar",
      mowing_overlap: "Solapamiento de corte", stay_out_mowing_priority: "Corte alrededor de zonas de exclusión",
      stripe_width: "Anchura de franja", stripe_track_shift: "Desplazar las pasadas de las franjas",
      stripe_reference_point: "Punto de referencia de las franjas",
      flip_stripe_direction: "Invertir la dirección tras media rotación",
      mirror_stripe_direction: "Reflejar la dirección de las franjas", lines_per_stripe: "Pasadas por franja",
      with_outer_boundary: "Con el perímetro exterior", on_arrival: "Al llegar", disabled: "Omitir el corte alrededor de las zonas",
      vision_positioning: "Posicionamiento asistido por visión", daylight_only: "Cortar solo con luz diurna",
      boundary_edge_detection: "Detección del borde", obstacle_avoidance: "Detección de obstáculos",
      obstacle_avoidance_at_boundary: "Detección de obstáculos junto al perímetro", vision_obstacle_profile: "Perfil de obstáculos",
      random: "Aleatorio", systematic: "Sistemático", striping: "En franjas", lowest: "Mínima", low: "Baja", medium: "Media",
      high: "Alta", highest: "Máxima", default_pro: "Predeterminado", risk_objects_only: "Solo objetos de riesgo",
      residential_garden: "Jardín residencial",
    },
    save: "Guardar", cancel: "Cancelar", close: "Cerrar", fit: "Ajustar mapa", zoomIn: "Acercar", zoomOut: "Alejar",
    point: "Punto", addPoint: "Añadir punto", removePoint: "Quitar punto",
    undoPoint: "Deshacer cambio de punto", redoPoint: "Rehacer cambio de punto",
    usePosition: "Usar posición del robot", points: "Puntos (mm)", metre: "m",
    mapDrive: "Conducir hasta un punto", waypointAdded: "Posición del cortacésped añadida.",
    waypointExists: "Ya hay un punto en esta posición.",
    canvas: "Mapa de la instalación del cortacésped",
    draw: "Pulsa el plano para añadir un punto o arrastra un punto para moverlo.",
    drawRewilding: "Arrastra el interior para mover la zona. Arrastra un punto para cambiar su forma.",
    active: "Posición del cortacésped", pick: "Selecciona un elemento en el plano o en la lista.",
    deleteTitle: "¿Eliminar este elemento?",
    deleteArea: "También se eliminarán las misiones de corte vinculadas.",
    reviewDocking: "Revisar punto de acoplamiento", dockingPreview: "Nuevo punto de acoplamiento",
    dockingReview: "Rutas que se actualizarán: {count}. Comprueba que los nuevos tramos estén despejados antes de guardar.",
    dockingReviewStation: "Revisa la base y el punto de acoplamiento antes de guardar el mapa de la instalación.",
    dockingUnchanged: "El mapa ya usa el nuevo punto de acoplamiento.",
    work_area: "Área de trabajo", stay_out_zone: "Zona de exclusión",
    rewilding_zone: "Zona de renaturalización", island: "Isla", transport_area: "Área de paso",
    transport_path: "Ruta de paso", poi_path: "Ruta al punto de interés",
    charging_station: "Estación de carga", unknown: "Elemento del mapa",
  },
};

function rewildingOutline(features) {
  const lawn = features.find(feature => feature.type === "work_area")?.points;
  if (!lawn || lawn.length < 3) return [];
  const origin = lawn[0];
  let twiceArea = 0;
  let minX = origin.x_mm, maxX = origin.x_mm, minY = origin.y_mm, maxY = origin.y_mm;
  for (const [index, point] of lawn.entries()) {
    const next = lawn[(index + 1) % lawn.length];
    twiceArea += (point.x_mm - origin.x_mm) * (next.y_mm - origin.y_mm)
      - (point.y_mm - origin.y_mm) * (next.x_mm - origin.x_mm);
    minX = Math.min(minX, point.x_mm);
    maxX = Math.max(maxX, point.x_mm);
    minY = Math.min(minY, point.y_mm);
    maxY = Math.max(maxY, point.y_mm);
  }
  const radius = Math.floor(Math.sqrt(Math.abs(twiceArea) * 0.1 / (3 * Math.sqrt(3))));
  if (radius < 2) return [];
  return Array.from({ length: 6 }, (_, index) => {
    const angle = index * Math.PI / 3;
    return {
      x_mm: Math.round((minX + maxX) / 2 + radius * Math.cos(angle)),
      y_mm: Math.round((minY + maxY) / 2 + radius * Math.sin(angle)),
    };
  });
}

function validMapPoint(point) {
  return [point?.x_mm, point?.y_mm].every(value =>
    Number.isInteger(value) && value >= -2147483648 && value <= 2147483647);
}

function clockSeconds(value) {
  const [hours, minutes, seconds = 0] = value.split(":").map(Number);
  return hours * 3600 + minutes * 60 + seconds;
}

function clockLabel(value) {
  return [Math.floor(value / 3600), Math.floor(value / 60) % 60, value % 60]
    .map(part => String(part).padStart(2, "0")).join(":");
}

function labeledOption(value, label) {
  const option = document.createElement("option");
  option.value = value;
  option.textContent = label;
  return option;
}

function pointNearSegment(x, y, a, b) {
  const dx = b.x - a.x;
  const dy = b.y - a.y;
  const distance = dx * dx + dy * dy;
  const fraction = distance ? Math.max(0, Math.min(1, ((x - a.x) * dx + (y - a.y) * dy) / distance)) : 0;
  return Math.hypot(x - a.x - fraction * dx, y - a.y - fraction * dy) < 9;
}

function containsPoint(points, x, y, line) {
  let inside = false;
  for (let i = 0; i < points.length; i++) {
    const a = points[i];
    const b = points[(i + 1) % points.length];
    if ((i + 1 < points.length || !line) && pointNearSegment(x, y, a, b)) return true;
    if ((a.y > y) !== (b.y > y) && x < (b.x - a.x) * (y - a.y) / (b.y - a.y) + a.x) {
      inside = !inside;
    }
  }
  return !line && inside;
}

class AutomowerMaps extends HTMLElement {
  constructor() {
    super();
    this.copy = COPY.en;
    this.mowers = [];
    this.features = [];
    this.background = [];
    this.selected = null;
    this.draft = null;
    this.dockingPreview = null;
    this.busy = false;
    this.zoom = 1;
    this.center = { x_mm: 0, y_mm: 0 };
    this.extent = { width: 30000, height: 22000 };
    const root = this.attachShadow({ mode: "open" });
    root.innerHTML = `
      <style>
        :host { display: block; color: var(--primary-text-color, #202a26);
          font-family: var(--ha-font-family-body, system-ui, sans-serif);
          --line: var(--divider-color, #dce3de); --muted: var(--secondary-text-color, #516359);
          --accent: var(--primary-color, #267355); --surface: var(--card-background-color, #fff); }
        * { box-sizing: border-box; }
        [hidden] { display: none !important; }
        main { max-width: 90rem; padding: clamp(1rem, 3vw, 2.5rem); margin: auto; }
        h1 { font-size: clamp(1.6rem, 3.5vw, 2.4rem); font-weight: 650; letter-spacing: -0.035em; margin: 0 0 0.75rem; }
        h2 { font-size: 1rem; margin: 0; font-weight: 650; }
        p { margin: 0; }
        header { padding-bottom: 1rem; }
        .toolbar, .actions { display: flex; flex-wrap: wrap; align-items: end; gap: 0.55rem; }
        label { display: grid; gap: 0.28rem; font-size: 0.86rem; color: var(--muted); }
        select, input, button { font: inherit; color: var(--primary-text-color, #202a26);
          background: var(--surface); border: 1px solid var(--line); border-radius: 7px; min-height: 2.55rem; }
        select, input { padding: 0.46rem 0.6rem; min-width: 0; }
        .toolbar select { min-width: min(12rem, 100%); }
        button { cursor: pointer; padding: 0.4rem 0.72rem; font-weight: 550; }
        button:hover:not(:disabled) { border-color: var(--accent); }
        button:disabled { opacity: 0.55; cursor: default; }
        button:focus-visible, select:focus-visible, input:focus-visible, canvas:focus-visible {
          outline: 2px solid var(--accent); outline-offset: 2px; }
        .primary { background: var(--accent); color: var(--text-primary-color, #fff); border-color: transparent; }
        .danger { color: var(--error-color, #96327a); }
        #status { min-height: 1.5rem; color: var(--muted); margin-top: 0.65rem; font-size: 0.88rem; overflow-wrap: anywhere; }
        #status[data-error="true"] { color: var(--error-color, #a23941); }
        .workspace { display: grid; grid-template-columns: minmax(0, 1fr) minmax(14rem, 17rem);
          border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
        .map { position: relative; min-width: 0; overflow: hidden;
          background: color-mix(in srgb, var(--surface) 93%, #66917c); }
        canvas { display: block; width: 100%; height: clamp(22rem, 63vh, 48rem); }
        canvas[data-drawing="true"] { touch-action: none; cursor: crosshair; }
        .mapTools { position: absolute; right: 0.7rem; bottom: 0.7rem; display: flex; gap: 0.32rem; }
        .mapTools button { min-width: 2.5rem; }
        #scale { position: absolute; bottom: 0.85rem; left: 0.85rem; pointer-events: none;
          border-bottom: 2px solid var(--muted); color: var(--muted); font-size: 0.73rem;
          text-align: center; padding-bottom: 0.15rem; font-variant-numeric: tabular-nums; }
        aside { padding: 1rem 0 1rem 1rem; border-left: 1px solid var(--line); min-width: 0; }
        #features-list { display: grid; margin: 0.55rem 0 0.8rem; max-height: 14rem; overflow: auto; }
        #features-list button { border: 0; border-bottom: 1px solid var(--line); border-radius: 0;
          text-align: left; padding-left: 0.45rem; display: flex; align-items: center; gap: 0.5rem;
          min-width: 0; font-weight: 450; }
        #features-list button span { overflow-wrap: anywhere; }
        #features-list button i { width: 0.55rem; height: 0.55rem; border-radius: 50%; flex: none; }
        #features-list button[aria-pressed="true"] { background: color-mix(in srgb, var(--surface) 85%, var(--accent)); }
        #selected-title { overflow-wrap: anywhere; }
        #selected-actions, #draft { display: grid; gap: 0.65rem; }
        #add, #review-docking { margin-top: 0.65rem; }
        #docking-preview { display: grid; gap: 0.65rem; }
        #editor-note, #selection-hint { color: var(--muted); font-size: 0.82rem; }
        #map-drive { margin-bottom: 0.65rem; }
        #map-drive summary { cursor: pointer; }
        #points { display: grid; gap: 0.28rem; max-height: 12rem; overflow: auto; }
        .point { display: grid; grid-template-columns: 1fr 1fr auto; gap: 0.24rem; align-items: center; }
        .point input { width: 100%; height: 2rem; padding: 0.25rem; font-variant-numeric: tabular-nums; }
        .point button { padding-inline: 0.45rem; }
        .checkbox { display: flex; flex-direction: row; align-items: center; }
        .checkbox input { min-height: auto; accent-color: var(--accent); }
        dialog { max-width: min(28rem, 90vw); border: 1px solid var(--line); border-radius: 8px;
          background: var(--surface); color: inherit; padding: 1.25rem; }
        dialog::backdrop { background: #14221c80; }
        dialog p { margin: 0.7rem 0 1rem; }
        #schedule-dialog { width: min(32rem, calc(100vw - 3rem)); max-height: 80vh; overflow: auto; }
        #schedule-list { display: grid; gap: 0.65rem; margin-bottom: 0.9rem; }
        .schedule-interval { border: 1px solid var(--line); border-radius: 7px; padding: 0.7rem; min-width: 0; }
        .schedule-days { display: flex; flex-wrap: wrap; gap: 0.55rem; margin: 0.65rem 0; }
        .schedule-days label { display: flex; align-items: center; }
        .schedule-days input { min-height: auto; accent-color: var(--accent); }
        #schedule-error { color: var(--error-color, #a23941); }
        #mowing-fields { display: grid; gap: 0.75rem; margin: 0.85rem 0; }
        #mowing-result[data-error="true"] { color: var(--error-color, #a23941); }
        @media (max-width: 700px) {
          .workspace { grid-template-columns: 1fr; }
          aside { padding: 0.8rem 0; border-left: 0; border-top: 1px solid var(--line); }
          canvas { height: clamp(18rem, 49svh, 29rem); }
          .toolbar select { min-width: 8rem; }
        }
      </style>
      <main>
        <header>
          <h1 data-text="title"></h1>
          <div class="toolbar" id="toolbar" hidden>
            <label><span data-text="mower"></span><select id="mowers"></select></label>
            <label><span data-text="map"></span><select id="maps"></select></label>
            <button type="button" id="reload" data-text="reload"></button>
          </div>
          <p id="status" role="status" aria-live="polite"></p>
        </header>
        <div class="workspace" id="workspace" hidden>
          <div class="map">
            <canvas id="canvas" tabindex="0"></canvas>
            <span id="scale"></span>
            <div class="mapTools">
              <button type="button" id="zoom-out">−</button>
              <button type="button" id="zoom-in">+</button>
              <button type="button" id="fit" data-text="fit"></button>
            </div>
          </div>
          <aside>
            <section id="feature-view">
              <h2 data-text="features"></h2>
              <div id="features-list"></div>
              <div id="selected-actions" hidden>
                <strong id="selected-title"></strong>
                <div class="actions">
                  <button type="button" id="geometry" data-text="geometry"></button>
                  <button type="button" id="settings" data-text="settings"></button>
                  <button type="button" id="schedule" data-text="schedule"></button>
                  <button type="button" id="mowing" data-text="mowingSettings"></button>
                  <button type="button" id="remove" class="danger" data-text="remove"></button>
                </div>
              </div>
              <p id="selection-hint"></p>
              <button type="button" id="add" class="primary" data-text="add"></button>
              <section id="saved-draft" hidden>
                <p id="draft-stale" data-text="draftStale" hidden></p>
                <div class="actions">
                  <button type="button" id="resume-draft" data-text="resumeDraft"></button>
                  <button type="button" id="discard-draft" data-text="discardDraft"></button>
                </div>
              </section>
              <button type="button" id="review-docking" data-text="reviewDocking"></button>
            </section>
            <section id="docking-preview" hidden>
              <h2 data-text="dockingPreview"></h2>
              <p id="docking-review"></p>
              <div class="actions">
                <button type="button" id="cancel-docking" data-text="cancel"></button>
                <button type="button" id="save-docking" class="primary" data-text="save"></button>
              </div>
            </section>
            <form id="draft" hidden>
              <h2 id="editor-title"></h2>
              <label id="type-field"><span data-text="type"></span><select id="type"></select></label>
              <label id="name-field"><span data-text="name"></span><input id="name" type="text"></label>
              <label id="width-field"><span data-text="width"></span><input id="width" type="number" step="1"></label>
              <label id="enabled-field" class="checkbox"><input id="enabled" type="checkbox"><span data-text="enabled"></span></label>
              <label id="full-day-field" class="checkbox"><input id="full-day" type="checkbox"><span data-text="fullDay"></span></label>
              <div id="geometry-fields">
                <p id="editor-note" data-text="draw"></p>
                <details id="map-drive" hidden>
                  <summary data-text="mapDrive"></summary>
                  <div id="drive-controls"></div>
                </details>
                <div class="actions">
                  <button type="button" id="add-point" data-text="addPoint"></button>
                  <button type="button" id="position-point" data-text="usePosition"></button>
                  <button type="button" id="undo-point" data-text="undoPoint"></button>
                  <button type="button" id="redo-point" data-text="redoPoint"></button>
                </div>
                <p data-text="points"></p>
                <div id="points"></div>
              </div>
              <div class="actions">
                <button type="submit" id="save" class="primary" data-text="save"></button>
                <button type="button" id="resume-later" data-text="resumeLater" hidden></button>
                <button type="button" id="cancel" data-text="cancel"></button>
              </div>
            </form>
          </aside>
        </div>
        <dialog id="delete-dialog" aria-labelledby="delete-title">
          <h2 id="delete-title" data-text="deleteTitle"></h2>
          <p id="delete-detail"></p>
          <form method="dialog" class="actions">
            <button value="cancel" data-text="cancel" autofocus></button>
            <button value="delete" class="danger" data-text="remove"></button>
          </form>
        </dialog>
        <dialog id="mowing-dialog" aria-labelledby="mowing-title">
          <form id="mowing-form">
            <h2 id="mowing-title"></h2>
            <div id="mowing-progress" hidden>
              <p id="mowing-progress-label" role="status"></p>
              <progress id="mowing-progress-bar" max="100" aria-labelledby="mowing-progress-label"></progress>
              <button type="button" id="reset-progress" data-text="resetProgress" hidden></button>
            </div>
            <section id="mowing-history" aria-labelledby="mowing-history-title" hidden>
              <h3 id="mowing-history-title" data-text="mowingHistory"></h3>
              <dl id="mowing-history-values"></dl>
            </section>
            <p id="mowing-stripe-lines" hidden></p>
            <p id="mowing-empty" data-text="mowingEmpty" hidden></p>
            <div id="mowing-fields" hidden>
              <label><span data-text="mowingSetting"></span><select id="mowing-setting"></select></label>
              <label><span id="mowing-value-label"></span><span id="mowing-value"></span></label>
              <button type="button" id="reset-stripe-point" data-text="resetStripePoint" hidden></button>
            </div>
            <div class="actions" id="mow-timed" hidden>
              <label><span data-text="mowDuration"></span><select id="mow-duration"></select></label>
              <button type="button" id="mow-for" data-text="startMowing"></button>
            </div>
            <div class="actions">
              <button type="submit" id="mowing-save" class="primary" data-text="save"></button>
              <button type="button" id="mow-until-complete" data-text="mowUntilComplete" hidden></button>
              <button type="button" id="mowing-close" data-text="close"></button>
            </div>
            <p id="mowing-result" role="status" aria-live="polite" hidden></p>
          </form>
        </dialog>
        <dialog id="reset-progress-dialog" aria-labelledby="reset-progress-title" aria-describedby="reset-progress-detail">
          <h2 id="reset-progress-title" data-text="resetProgress"></h2>
          <p id="reset-progress-detail" data-text="resetProgressDetail"></p>
          <form method="dialog" class="actions">
            <button value="cancel" data-text="cancel" autofocus></button>
            <button value="reset" class="danger" data-text="resetProgress"></button>
          </form>
        </dialog>
        <dialog id="secondary-dialog" aria-labelledby="secondary-title" aria-describedby="secondary-detail">
          <h2 id="secondary-title" data-text="noTransport"></h2>
          <p id="secondary-detail" data-text="moveToSecondary"></p>
          <p id="secondary-battery" data-text="secondaryUntilBattery" hidden></p>
          <form method="dialog" class="actions">
            <button value="cancel" data-text="cancel" autofocus></button>
            <button value="start" class="primary" data-text="startMowing"></button>
          </form>
        </dialog>
        <dialog id="schedule-dialog" aria-labelledby="schedule-title">
          <form id="schedule-form">
            <h2 id="schedule-title"></h2>
            <p><span data-text="scheduleHint"></span> <span id="schedule-zone"></span></p>
            <p id="schedule-empty" data-text="emptySchedule"></p>
            <div id="schedule-list"></div>
            <p id="schedule-error" role="alert" hidden></p>
            <div class="actions">
              <button type="button" id="schedule-add" data-text="addInterval"></button>
              <button type="submit" id="schedule-save" class="primary" data-text="save"></button>
              <button type="button" id="schedule-cancel" data-text="cancel"></button>
            </div>
          </form>
        </dialog>
      </main>`;
    this.ui = Object.fromEntries([...root.querySelectorAll("[id]")].map(el => [el.id, el]));
    this.canvas = this.ui.canvas;
    this.context = this.canvas.getContext("2d");
    this.observer = new ResizeObserver(() => this._draw());
    this._bind();
    this._localize();
  }

  _bind() {
    const ui = this.ui;
    ui.mowers.addEventListener("change", () => { this._chooseMower(); this._loadMap(); });
    ui.maps.addEventListener("change", () => this._loadMap());
    ui.reload.addEventListener("click", () => {
      if (this.mower) this._loadMap();
      else {
        this.loadedConnection = null;
        this._discover();
      }
    });
    ui.fit.addEventListener("click", () => { this._fit(); this._draw(); });
    for (const [id, factor] of [["zoom-in", 1.45], ["zoom-out", 1 / 1.45]]) {
      ui[id].addEventListener("click", () => {
        this.zoom = Math.max(0.15, Math.min(12, this.zoom * factor));
        this._draw();
      });
    }
    for (const mode of ["add", "geometry", "settings"]) {
      ui[mode].addEventListener("click", () => this._begin(mode));
    }
    ui.cancel.addEventListener("click", () => this._closeDraft());
    ui["map-drive"].addEventListener("toggle", () => this._toggleMapDrive());
    ui["resume-later"].addEventListener("click", () => this._saveDraftForLater());
    ui["resume-draft"].addEventListener("click", () => this._resumeDraft());
    ui["discard-draft"].addEventListener("click", () => this._updateSavedDraft(null));
    ui["review-docking"].addEventListener("click", () => this._previewDocking());
    ui["cancel-docking"].addEventListener("click", () => this._cancelDockingPreview());
    ui["save-docking"].addEventListener("click", () => {
      if (!this.dockingPreview) return;
      this._write("apply_docking_reconnection", {
        expected_docking_revision: this.dockingPreview.revision,
      });
    });
    ui.draft.addEventListener("submit", event => { event.preventDefault(); this._save(); });
    ui.type.addEventListener("change", () => {
      this.draft.type = ui.type.value;
      if (this.draft.type === "rewilding_zone" && !this.draft.points.length) {
        this._changePoints(rewildingOutline(this.background));
        this._renderPoints();
      }
      this._toggleEditorFields();
    });
    ui.name.addEventListener("input", () => this._renderActions());
    ui.width.addEventListener("input", () => this._renderActions());
    ui["add-point"].addEventListener("click", () => this._addPoint({ ...this.center }));
    ui["position-point"].addEventListener("click", () => this._addMowerPoint());
    ui["undo-point"].addEventListener("click", () => this._restorePoints("undo", "redo"));
    ui["redo-point"].addEventListener("click", () => this._restorePoints("redo", "undo"));
    ui.schedule.addEventListener("click", () => this._openSchedule());
    ui.mowing.addEventListener("click", () => this._openMowing());
    ui["mowing-setting"].addEventListener("change", () => this._renderMowingValue());
    ui["reset-stripe-point"].addEventListener("click", () => this._saveMowing(true));
    ui["mowing-close"].addEventListener("click", () => ui["mowing-dialog"].close());
    ui["mowing-dialog"].addEventListener("close", () => clearTimeout(this.mowingProgressTimer));
    ui["reset-progress"].addEventListener("click", () => {
      if (this.busy || ui["reset-progress"].hidden) return;
      this.progressToReset = this.mowingDisplayedProgress;
      ui["reset-progress-dialog"].returnValue = "cancel";
      ui["reset-progress-dialog"].showModal();
    });
    ui["reset-progress-dialog"].addEventListener("close", () => {
      if (ui["reset-progress-dialog"].returnValue === "reset" && ui["mowing-dialog"].open) {
        this._resetMowingProgress(this.progressToReset);
      }
    });
    ui["mow-for"].addEventListener("click", () =>
      this._startMappedMowing({minutes: Number(ui["mow-duration"].value)}));
    ui["mow-until-complete"].addEventListener("click", () => {
      if (this.busy) return;
      const pattern = this.mowingSnapshot.secondary_mowing;
      if (!pattern) {
        this._startMappedMowing();
        return;
      }
      ui["secondary-battery"].hidden = pattern !== "random";
      ui["secondary-dialog"].returnValue = "cancel";
      ui["secondary-dialog"].showModal();
    });
    ui["secondary-dialog"].addEventListener("close", () => {
      if (ui["secondary-dialog"].returnValue === "start" && ui["mowing-dialog"].open) {
        this._startMappedMowing({secondary: true});
      }
    });
    ui["mowing-dialog"].addEventListener("cancel", event => {
      if (this.busy) event.preventDefault();
    });
    ui["mowing-form"].addEventListener("submit", event => {
      event.preventDefault();
      this._saveMowing();
    });
    ui["schedule-add"].addEventListener("click", () => this._addScheduleInterval());
    ui["schedule-cancel"].addEventListener("click", () => ui["schedule-dialog"].close());
    ui["schedule-dialog"].addEventListener("cancel", event => {
      if (this.busy) event.preventDefault();
    });
    ui["schedule-form"].addEventListener("submit", event => {
      event.preventDefault();
      this._saveSchedule();
    });
    ui.remove.addEventListener("click", () => {
      const feature = this.selected;
      if (!feature?.editable) return;
      ui["delete-detail"].textContent = [feature.name || this.copy[feature.type],
        feature.type === "work_area" ? this.copy.deleteArea : ""].filter(Boolean).join(" ");
      this._status("");
      ui["delete-dialog"].returnValue = "cancel";
      ui["delete-dialog"].showModal();
    });
    ui["delete-dialog"].addEventListener("close", () => {
      if (ui["delete-dialog"].returnValue === "delete" && this.selected?.editable) {
        this._write("delete_map_feature", { feature_id: this.selected.id });
      }
    });
    this.canvas.addEventListener("pointerdown", event => this._pointerDown(event));
    this.canvas.addEventListener("pointermove", event => this._pointerMove(event));
    for (const kind of ["pointerup", "pointercancel", "lostpointercapture"]) {
      this.canvas.addEventListener(kind, event => {
        if (event.pointerId === this.drag?.id) {
          this._recordPointChange(this.drag.points);
          this.drag = null;
          this._renderPoints();
        }
      });
    }
  }

  set hass(hass) {
    const connectionChanged = this._hass?.connection !== hass.connection;
    const copy = hass.language?.startsWith("es") ? COPY.es : COPY.en;
    this._hass = hass;
    const drive = this.ui["drive-controls"].firstElementChild;
    if (drive) drive.hass = hass;
    if (this.copy !== copy) {
      this.copy = copy;
      this._localize();
    }
    if (connectionChanged || !this.loadedConnection) this._discover();
  }

  connectedCallback() {
    this.observer.observe(this.canvas);
    this._discover();
  }

  disconnectedCallback() {
    this.observer.disconnect();
    clearTimeout(this.mowingProgressTimer);
    this.loadedConnection = null;
    this.sequence = (this.sequence || 0) + 1;
  }

  _localize() {
    for (const el of this.shadowRoot.querySelectorAll("[data-text]")) {
      el.textContent = this.copy[el.dataset.text];
    }
    this.canvas.setAttribute("aria-label", this.copy.canvas);
    this.ui["zoom-in"].ariaLabel = this.copy.zoomIn;
    this.ui["zoom-out"].ariaLabel = this.copy.zoomOut;
    if (this.ui.maps.options.length) {
      for (const option of this.ui.maps.options) option.textContent = this.copy[option.value];
    }
    this._listFeatures();
    this._renderActions();
  }

  _status(text = "", error = false) {
    this.ui.status.textContent = text;
    this.ui.status.dataset.error = String(error);
  }

  async _discover() {
    const connection = this._hass?.connection;
    if (!this.isConnected || !connection || this.loadedConnection === connection) return;
    this.loadedConnection = connection;
    this.sequence = (this.sequence || 0) + 1;
    const sequence = this.sequence;
    this.busy = false;
    this._closeDraft();
    this.dockingPreview = null;
    this.savedDraft = null;
    this.savedDraftKey = null;
    this.mower = null;
    this.ui.toolbar.hidden = true;
    this.ui.workspace.hidden = true;
    this._status(this.copy.discovering);
    try {
      const mowers = await this._hass.callWS({ type: `${DOMAIN}/maps_list` });
      if (!this.isConnected || sequence !== this.sequence) return;
      this.mowers = mowers;
      if (!mowers.length) {
        this._showDiscoveryRetry();
        this._status(this.copy.noMowers);
        return;
      }
      this.ui.mowers.replaceChildren(...mowers.map(mower => labeledOption(mower.entity_id, mower.name)));
      this.ui.mowers.parentElement.hidden = false;
      this.ui.maps.parentElement.hidden = false;
      this.ui.toolbar.hidden = false;
      this._chooseMower();
      await this._loadMap();
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) {
        this._showDiscoveryRetry();
        this._status(error.message || this.copy.failed, true);
      }
    }
  }

  _showDiscoveryRetry() {
    this.ui.toolbar.hidden = false;
    this.ui.mowers.parentElement.hidden = true;
    this.ui.maps.parentElement.hidden = true;
  }

  _chooseMower() {
    this.mower = this.mowers.find(mower => mower.entity_id === this.ui.mowers.value);
    const maps = this.mower?.maps || [];
    this.ui.maps.replaceChildren(...maps.map(kind => labeledOption(kind, this.copy[kind])));
    this.ui.maps.value = maps.includes("site") ? "site" : maps.includes("zones") ? "zones" : maps[0] || "";
  }

  async _action(service, data = {}, returnResponse = true) {
    const entityId = this.mower.entity_id;
    const result = await this._hass.callWS({
      type: "call_service", domain: DOMAIN, service, target: { entity_id: entityId },
      service_data: data, return_response: returnResponse,
    });
    if (!returnResponse) return;
    if (!result?.response?.[entityId]) throw new Error(this.copy.failed);
    return result.response[entityId];
  }

  async _loadMap(selectedId = null, note = "", noteIsWarning = false) {
    const kind = this.ui.maps.value;
    if (!this.mower || !kind || this.busy) return;
    const sequence = ++this.sequence;
    this._closeDraft();
    this.dockingPreview = null;
    this.busy = true;
    this.map = null;
    this.selected = null;
    this.features = [];
    this.background = [];
    this.backgroundChecksum = null;
    this.savedDraft = null;
    this.savedDraftKey = null;
    this.pose = null;
    this.ui.workspace.hidden = false;
    this._status(this.copy.loading);
    this._listFeatures();
    this._renderActions();
    this._draw();
    try {
      const map = await this._action("get_map_features", { map_type: kind });
      if (!this.isConnected || sequence !== this.sequence) return;
      this.map = map;
      this.features = map.features || [];
      this.selected = this.features.find(feature => feature.id === selectedId) || null;
      if (kind === "zones" && this.mower.maps.includes("generated")) {
        try {
          const background = await this._action("get_map_features", { map_type: "generated" });
          if (!this.isConnected || sequence !== this.sequence) return;
          this.background = background.features || [];
          this.backgroundChecksum = background.checksum ?? null;
        } catch {
          // The editable zone data is already available.
        }
      }
      try {
        const position = (await this._action("get_position")).local;
        if (!this.isConnected || sequence !== this.sequence) return;
        if (Number.isInteger(position?.x_mm) && Number.isInteger(position?.y_mm)) this.pose = position;
      } catch {
        // Some firmware reports map geometry without a live local position.
      }
      if (!this.isConnected || sequence !== this.sequence) return;
      if (map.can_create && map.checksum && this.mower.entry_id && map.creatable_types?.length) {
        const key = `${DOMAIN}_map_draft_${this.mower.entry_id}_${kind}_${map.installation_id ?? "legacy"}`;
        try {
          const savedDraft = await this._readSavedDraft(key);
          if (!this.isConnected || sequence !== this.sequence) return;
          this.savedDraft = savedDraft;
          this.savedDraftKey = key;
        } catch {
          // Maps are usable if the frontend user store is unavailable.
        }
      }
      if (!this.isConnected || sequence !== this.sequence) return;
      this._fit();
      this._status(note || (map.available || map.can_create ? "" : this.copy.unavailable), noteIsWarning);
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) {
        this._status([note, error.message || this.copy.failed].filter(Boolean).join(" "), true);
      }
    } finally {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._listFeatures();
        this._renderActions();
        this._draw();
      }
    }
  }

  _listFeatures() {
    const list = this.ui["features-list"];
    list.replaceChildren();
    for (const feature of this.features) {
      const row = document.createElement("button");
      const color = document.createElement("i");
      const label = document.createElement("span");
      row.type = "button";
      row.setAttribute("aria-pressed", String(this.selected === feature));
      color.style.backgroundColor = COLORS[feature.type] || COLORS.unknown;
      label.textContent = feature.name || this.copy[feature.type] || this.copy.unknown;
      row.append(color, label);
      row.addEventListener("click", () => this._select(feature));
      list.append(row);
    }
    this.ui["selection-hint"].textContent = this.features.length ? this.copy.pick : this.copy.empty;
    this.ui["selection-hint"].hidden = Boolean(this.selected) || !this.map;
  }

  _select(feature) {
    if (this.busy || this.draft || this.dockingPreview) return;
    this.selected = feature;
    this._listFeatures();
    this._renderActions();
    this._draw();
  }

  _renderActions() {
    const ui = this.ui;
    const editing = Boolean(this.draft || this.dockingPreview);
    for (const key of ["mowers", "maps", "reload"]) ui[key].disabled = this.busy || editing;
    ui["feature-view"].hidden = editing;
    ui["review-docking"].hidden = !this.map?.can_reconnect_docking_paths;
    ui["review-docking"].disabled = this.busy;
    ui["docking-preview"].hidden = !this.dockingPreview;
    if (this.dockingPreview) {
      ui["docking-review"].textContent = this.dockingPreview.paths
        ? this.copy.dockingReview.replace("{count}", this.dockingPreview.paths)
        : this.copy.dockingReviewStation;
      ui["save-docking"].disabled = this.busy;
      ui["cancel-docking"].disabled = this.busy;
    }
    ui["selected-actions"].hidden = !this.selected;
    ui["selected-title"].textContent = this.selected?.name || this.copy[this.selected?.type] || "";
    ui.add.hidden = Boolean(this.savedDraft) || !this.map?.can_create || !this.map?.creatable_types?.length;
    ui.add.disabled = this.busy;
    ui["saved-draft"].hidden = !this.savedDraft;
    const canResume = this._canResumeDraft();
    ui["draft-stale"].hidden = !this.savedDraft || canResume;
    ui["resume-draft"].hidden = !canResume;
    ui["resume-draft"].disabled = this.busy;
    ui["discard-draft"].disabled = this.busy;
    ui.geometry.hidden = !this.selected?.editable;
    ui.settings.hidden = !this.selected?.editable_settings?.length;
    ui.schedule.hidden = this.selected?.type !== "work_area" || !this.selected.editable
      || !this.map?.can_schedule_full_day;
    ui.mowing.hidden = this.selected?.type !== "work_area" || !this.selected.editable
      || !this.map?.creatable_types?.includes("work_area");
    ui.remove.hidden = !this.selected?.editable;
    for (const key of ["geometry", "settings", "schedule", "mowing", "remove"]) ui[key].disabled = this.busy;
    ui.draft.hidden = !this.draft;
    for (const control of ui.draft.elements) control.disabled = this.busy;
    if (!this.draft) return;
    for (const key of ["name", "width", "enabled", "type"]) {
      ui[key].disabled = this.busy || ui[`${key}-field`].hidden;
    }
    const editingGeometry = this.draft.mode !== "settings";
    this.canvas.dataset.drawing = String(editingGeometry && !this.busy);
    const showDrive = editingGeometry && this.map?.map_type === "site" && this.mower?.appdrive && this.mower.entry_id;
    const drive = ui["drive-controls"].firstElementChild;
    const driveActive = Boolean(drive?.controlActive);
    if (drive) drive.blocked = this.busy;
    ui["map-drive"].hidden = !showDrive;
    ui["position-point"].hidden = !this.pose && !showDrive;
    ui["position-point"].disabled = this.busy || driveActive || Boolean(this.drag || drive?.stopUnconfirmed);
    ui["undo-point"].disabled = this.busy || Boolean(this.drag) || !this.draft.undo.length;
    ui["redo-point"].disabled = this.busy || Boolean(this.drag) || !this.draft.redo.length;
    ui["editor-note"].textContent = this.draft.type === "rewilding_zone" && this.draft.points.length >= 3
      ? this.copy.drawRewilding : this.copy.draw;
    const validPoints = this.draft.points.every(validMapPoint);
    ui["resume-later"].hidden = this.draft.mode !== "add" || !this.savedDraftKey;
    ui["resume-later"].disabled = this.busy || driveActive || !validPoints || !this.draft.points.length;
    ui.save.disabled = this.busy || driveActive || Boolean(this.drag)
      || (!ui["name-field"].hidden && !ui.name.value.trim())
      || (!ui["width-field"].hidden && (!ui.width.value || !ui.width.validity.valid))
      || (editingGeometry && (!validPoints || this.draft.points.length < (LINE_TYPES.has(this.draft.type) ? 2 : 3)));
  }

  _begin(mode, saved = null) {
    if (this.busy || !this.map?.checksum) return;
    if (mode === "add" ? !this.map.can_create : !this.selected?.editable) return;
    const options = this.map.creatable_types || [];
    this.draft = {
      mode, type: mode === "add" ? saved?.type ?? options[0] : this.selected.type,
      points: mode === "add" ? saved?.points.map(point => ({ ...point })) ?? []
        : this.selected.points.map(point => ({ ...point })),
      undo: [],
      redo: [],
    };
    if (mode === "geometry" && !LINE_TYPES.has(this.draft.type)) {
      const first = this.draft.points[0];
      const last = this.draft.points.at(-1);
      if (first && last && first.x_mm === last.x_mm && first.y_mm === last.y_mm) {
        this.draft.points.pop();
      }
    }
    const ui = this.ui;
    ui["editor-title"].textContent = this.copy[mode];
    ui.type.replaceChildren(...options.map(type => labeledOption(type, this.copy[type])));
    ui.type.value = this.draft.type;
    ui.name.value = mode === "add" ? saved?.name ?? "" : this.selected.name;
    const limits = this.selected?.width_limits_mm || this.map.path_width_limits_mm || { min: 3000, max: 5000 };
    ui.width.min = limits.min;
    ui.width.max = limits.max;
    ui.width.value = mode === "add" ? saved?.width ?? limits.min : this.selected.width_mm ?? limits.min;
    ui.enabled.checked = mode === "add" || this.selected.enabled;
    ui["full-day"].checked = saved?.fullDay === true;
    this._status("");
    this._toggleEditorFields();
    this._renderPoints();
    if (mode === "add") ui.name.focus();
    else if (mode === "geometry") this.canvas.focus();
  }

  _toggleEditorFields() {
    const mode = this.draft.mode;
    const fields = this.selected?.editable_settings || [];
    this.ui["type-field"].hidden = mode !== "add";
    this.ui["name-field"].hidden = mode !== "add" && (mode !== "settings" || !fields.includes("name"));
    this.ui["width-field"].hidden = mode === "add"
      ? !LINE_TYPES.has(this.draft.type) : mode !== "settings" || !fields.includes("width_mm");
    this.ui["enabled-field"].hidden = mode !== "settings" || !fields.includes("enabled");
    const canSchedule = mode === "add" && this.draft.type === "work_area" && this.map.can_schedule_full_day;
    this.ui["full-day-field"].hidden = !canSchedule;
    if (!canSchedule) this.ui["full-day"].checked = false;
    this.ui["geometry-fields"].hidden = mode === "settings";
    this._renderActions();
    this._draw();
  }

  _closeDraft() {
    this.draft = null;
    this.drag = null;
    this.ui["map-drive"].open = false;
    this.ui["drive-controls"].replaceChildren();
    this.canvas.dataset.drawing = "false";
    this._renderActions();
    this._draw();
  }

  async _toggleMapDrive() {
    const section = this.ui["map-drive"];
    const controls = this.ui["drive-controls"];
    if (!section.open) {
      controls.firstElementChild?.stopControl();
      return;
    }
    if (section.hidden || controls.firstElementChild) return;
    const draft = this.draft;
    try {
      await import("./appdrive.js");
      if (!this.isConnected || this.draft !== draft || !section.open || controls.firstElementChild) return;
      const drive = document.createElement("automower-ble-appdrive");
      drive.embeddedEntryId = this.mower.entry_id;
      drive.hass = this._hass;
      drive.addEventListener("appdrive-activity", () => this._renderActions());
      controls.append(drive);
      this._renderActions();
    } catch (error) {
      if (this.isConnected && this.draft === draft) this._status(error.message || this.copy.failed, true);
    }
  }

  async _readSavedDraft(key) {
    const { value } = await this._hass.callWS({ type: "frontend/get_user_data", key });
    if (typeof value?.id !== "string" || !(value.expiresAt > Date.now())
      || !Array.isArray(value.points) || !value.points.length || !value.points.every(validMapPoint)) return null;
    return value;
  }

  _setSavedDraft(key, value) {
    return this._hass.callWS({ type: "frontend/set_user_data", key, value });
  }

  _canResumeDraft() {
    const saved = this.savedDraft;
    return Boolean(saved && saved.checksum === this.map?.checksum
      && saved.backgroundChecksum === this.backgroundChecksum
      && this.map.creatable_types?.includes(saved.type));
  }

  _resumeDraft() {
    if (this.busy || !this._canResumeDraft()) return;
    if (this.savedDraft.expiresAt <= Date.now()) {
      this.savedDraft = null;
      this._renderActions();
      this._status(this.copy.draftExpired);
      return;
    }
    this._begin("add", this.savedDraft);
  }

  _saveDraftForLater() {
    if (this.ui["resume-later"].hidden || this.ui["resume-later"].disabled) return;
    const now = Date.now();
    this._updateSavedDraft({
      id: `${now}-${Math.random()}`,
      expiresAt: now + DRAFT_LIFETIME_MS,
      checksum: this.map.checksum,
      backgroundChecksum: this.backgroundChecksum,
      type: this.draft.type,
      points: this.draft.points,
      name: this.ui.name.value,
      width: this.ui.width.value,
      fullDay: this.ui["full-day"].checked,
    });
  }

  async _updateSavedDraft(value) {
    if (this.busy || !this.savedDraftKey) return;
    const key = this.savedDraftKey;
    const sequence = this.sequence;
    const expectedId = this.savedDraft?.id;
    this.busy = true;
    this._renderActions();
    try {
      const current = await this._readSavedDraft(key);
      if (!this.isConnected || sequence !== this.sequence) return;
      if (current?.id !== expectedId) {
        this.savedDraft = current;
        this._status(this.copy.draftChanged, true);
        return;
      }
      await this._setSavedDraft(key, value);
      if (!this.isConnected || sequence !== this.sequence) return;
      this.savedDraft = value;
      if (value) this._closeDraft();
      this._status(value ? this.copy.draftSaved : this.copy.draftDiscarded);
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) {
        this._status(error.message || this.copy.draftStorageError, true);
      }
    } finally {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._renderActions();
      }
    }
  }

  _addPoint(point) {
    if (this.busy || !this.draft || this.draft.mode === "settings") return;
    this._changePoints([...this.draft.points, { x_mm: point.x_mm, y_mm: point.y_mm }]);
    this._renderPoints();
    this._draw();
  }

  async _addMowerPoint() {
    if (!this.draft || this.draft.mode === "settings"
      || this.ui["position-point"].hidden || this.ui["position-point"].disabled) return;
    const draft = this.draft;
    this.busy = true;
    this._renderActions();
    try {
      const data = {};
      if (Number.isInteger(this.map.installation_id)) data.expected_installation_id = this.map.installation_id;
      const pose = (await this._action("capture_map_point", data)).local;
      if (this.draft !== draft) return;
      if (!validMapPoint(pose)) throw new Error(this.copy.failed);
      this.pose = pose;
      if (draft.points.some(point => point.x_mm === pose.x_mm && point.y_mm === pose.y_mm)) {
        throw new Error(this.copy.waypointExists);
      }
      this._changePoints([...draft.points, { x_mm: pose.x_mm, y_mm: pose.y_mm }]);
      this._status(this.copy.waypointAdded);
    } catch (error) {
      if (this.draft === draft) this._status(error.message || this.copy.failed, true);
    } finally {
      if (this.draft === draft) {
        this.busy = false;
        this._renderPoints();
        this._draw();
      }
    }
  }

  _recordPointChange(previous) {
    const draft = this.draft;
    if (draft.points.length === previous.length && draft.points.every((point, index) =>
      Object.is(point.x_mm, previous[index].x_mm) && Object.is(point.y_mm, previous[index].y_mm))) return;
    draft.undo.push(previous);
    draft.redo.length = 0;
  }

  _changePoints(points) {
    const previous = this.draft.points;
    this.draft.points = points;
    this._recordPointChange(previous);
  }

  _restorePoints(from, to) {
    const draft = this.draft;
    if (this.busy || this.drag || !draft?.[from].length) return;
    draft[to].push(draft.points);
    draft.points = draft[from].pop();
    this._renderPoints();
    this._draw();
  }

  _renderPoints() {
    this.ui.points.replaceChildren();
    for (const [index, point] of (this.draft?.points || []).entries()) {
      const row = document.createElement("div");
      row.className = "point";
      for (const axis of ["x_mm", "y_mm"]) {
        const field = document.createElement("input");
        field.type = "number";
        field.step = "1";
        field.value = Number.isFinite(point[axis]) ? point[axis] : "";
        field.ariaLabel = `${this.copy.point} ${index + 1} ${axis}`;
        let recordEdit = true;
        field.addEventListener("focus", () => { recordEdit = true; });
        field.addEventListener("input", () => {
          const value = field.valueAsNumber;
          const current = this.draft.points[index];
          if (Object.is(value, current[axis])) return;
          const points = this.draft.points.slice();
          points[index] = { ...current, [axis]: value };
          if (recordEdit) {
            this._changePoints(points);
            recordEdit = false;
          } else {
            this.draft.points = points;
          }
          this._renderActions();
          this._draw();
        });
        row.append(field);
      }
      const remove = document.createElement("button");
      remove.type = "button";
      remove.textContent = "×";
      remove.ariaLabel = `${this.copy.removePoint} ${index + 1}`;
      remove.addEventListener("click", () => {
        this._changePoints(this.draft.points.filter((_, position) => index !== position));
        this._renderPoints();
        this._draw();
      });
      row.append(remove);
      this.ui.points.append(row);
    }
    this._renderActions();
  }

  async _save() {
    if (!this.draft || this.ui.save.disabled || this.busy) return;
    const ui = this.ui;
    const draft = this.draft;
    if (draft.mode === "geometry") {
      await this._write("edit_map_geometry", { feature_id: this.selected.id, points: draft.points });
    } else if (draft.mode === "settings") {
      const fields = { feature_id: this.selected.id };
      if (!ui["name-field"].hidden) fields.name = ui.name.value.trim();
      if (!ui["enabled-field"].hidden) fields.enabled = ui.enabled.checked;
      if (!ui["width-field"].hidden) fields.width_mm = ui.width.valueAsNumber;
      await this._write("set_map_feature_settings", fields);
    } else {
      const fields = { feature_type: draft.type, name: ui.name.value.trim(), points: draft.points };
      if (!ui["width-field"].hidden) fields.width_mm = ui.width.valueAsNumber;
      if (!ui["full-day-field"].hidden && ui["full-day"].checked) fields.schedule_full_day = true;
      await this._write("create_map_feature", fields);
    }
  }

  async _write(service, fields) {
    if (this.busy || !this.map?.checksum) return;
    const sequence = this.sequence;
    this.busy = true;
    this._status(this.copy.loading);
    this._renderActions();
    try {
      const result = await this._action(service, { ...fields, ...this._mapRevision() });
      if (!this.isConnected || sequence !== this.sequence) return;
      if (service === "create_map_feature" && this.savedDraft) {
        try {
          const key = this.savedDraftKey;
          const saved = await this._readSavedDraft(key);
          if (!this.isConnected || sequence !== this.sequence) return;
          if (saved?.id === this.savedDraft.id) await this._setSavedDraft(key, null);
        } catch {
          // The new map revision prevents resuming a draft that could not be cleared.
        }
      }
      if (!this.isConnected || sequence !== this.sequence) return;
      this.busy = false;
      const scheduleUnconfirmed = result.schedule_confirmed === false;
      const note = scheduleUnconfirmed ? this.copy.scheduleUnconfirmed
        : result.schedule_confirmed === true ? this.copy.scheduleSaved : this.copy.saved;
      await this._loadMap(result.feature_id, note, scheduleUnconfirmed);
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._status(error.message || this.copy.failed, true);
        this._renderActions();
      }
    }
  }

  async _previewDocking() {
    if (this.busy || this.draft || !this.map?.can_reconnect_docking_paths) return;
    const sequence = this.sequence;
    this.busy = true;
    this._status(this.copy.loading);
    this._renderActions();
    try {
      const plan = await this._action("get_docking_reconnection", this._mapRevision());
      if (!this.isConnected || sequence !== this.sequence) return;
      if (plan.changed) {
        this.dockingPreview = { revision: plan.docking_revision, paths: plan.updated_paths,
          original: this.features, selected: this.selected };
        this.features = plan.features;
        this.selected = null;
        this._fit();
      }
      this._status(plan.changed ? "" : this.copy.dockingUnchanged);
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) {
        this._status(error.message || this.copy.failed, true);
      }
    } finally {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._renderActions();
        this._draw();
      }
    }
  }

  _cancelDockingPreview() {
    if (this.busy || !this.dockingPreview) return;
    this.features = this.dockingPreview.original;
    this.selected = this.dockingPreview.selected;
    this.dockingPreview = null;
    this._status("");
    this._fit();
    this._listFeatures();
    this._renderActions();
    this._draw();
  }

  _mapRevision() {
    const revision = { map_type: this.map.map_type, expected_checksum: this.map.checksum };
    if (Number.isInteger(this.map.installation_id)) revision.expected_installation_id = this.map.installation_id;
    return revision;
  }

  _mowingLabel(key) {
    const prefix = "use_global_";
    const labels = this.copy.mowingLabels;
    if (key.startsWith(prefix)) {
      return `${this.copy.useMowerSetting} ${(labels[key.slice(prefix.length)] || key).toLocaleLowerCase()}`;
    }
    return labels[key] || key;
  }

  async _openMowing() {
    if (this.busy || this.ui.mowing.hidden) return;
    const sequence = this.sequence;
    const target = { feature_id: this.selected.id, ...this._mapRevision() };
    this.busy = true;
    this._renderActions();
    this._status(this.copy.loading);
    try {
      const snapshot = await this._action("get_map_work_area_mowing", target);
      if (!this.isConnected || sequence !== this.sequence) return;
      this.mowingTarget = target;
      this._showMowing(snapshot);
      this.ui["mowing-result"].hidden = true;
      this.ui["mowing-dialog"].showModal();
      this._scheduleMowingProgress();
      this._status();
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) this._status(error.message || this.copy.failed, true);
    } finally {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._renderActions();
      }
    }
  }

  _showMowing(snapshot, previousKey) {
    const ui = this.ui;
    this.mowingSnapshot = snapshot;
    ui["mowing-progress"].hidden = !Number.isInteger(snapshot.progress_percent);
    this._showMowingProgress(snapshot.progress_percent);
    this._showMowingHistory(snapshot.history);
    const lines = snapshot.settings.lines_per_stripe;
    ui["mowing-stripe-lines"].hidden = !Number.isInteger(lines);
    ui["mowing-stripe-lines"].textContent = Number.isInteger(lines)
      ? `${this.copy.mowingLabels.lines_per_stripe} · ${lines}` : "";
    ui["mowing-title"].textContent = `${this.copy.mowingSettings} · ${snapshot.name}`;
    const keys = snapshot.editable.includes("mowing_pattern_preset")
      && !snapshot.options.mowing_pattern?.includes("striping")
      ? snapshot.editable.filter(key => key !== "mowing_pattern") : snapshot.editable;
    ui["mowing-empty"].hidden = Boolean(keys.length);
    ui["mowing-fields"].hidden = !keys.length;
    ui["mowing-save"].hidden = !keys.length;
    const start = ui["mow-until-complete"];
    start.hidden = !snapshot.can_mow_until_complete && !snapshot.secondary_mowing;
    start.textContent = snapshot.secondary_mowing === "random"
      ? this.copy.mowSecondary : this.copy.mowUntilComplete;
    const durations = snapshot.mowing_durations || [];
    ui["mow-timed"].hidden = !durations.length;
    ui["mow-duration"].replaceChildren(...durations.map(minutes =>
      labeledOption(minutes, `${minutes / 60} ${this.copy.hours}`)));
    ui["mowing-setting"].replaceChildren(...keys.map(key => labeledOption(key, this._mowingLabel(key))));
    if (keys.includes(previousKey)) ui["mowing-setting"].value = previousKey;
    if (keys.length) this._renderMowingValue();
    else ui["mowing-value"].replaceChildren();
  }

  _showMowingHistory(history = {}) {
    const rows = [];
    const format = new Intl.DateTimeFormat(this._hass.language, {
      dateStyle: "medium", timeStyle: "short", timeZone: "UTC",
    });
    for (const [key, label] of Object.entries(this.copy.mowingHistoryLabels)) {
      const seconds = history[key];
      if (!Number.isInteger(seconds) || seconds <= 0 || seconds >= 0xffffffff) continue;
      const term = document.createElement("dt");
      term.textContent = label;
      const value = document.createElement("dd");
      value.textContent = format.format(seconds * 1000);
      rows.push(term, value);
    }
    this.ui["mowing-history-values"].replaceChildren(...rows);
    this.ui["mowing-history"].hidden = !rows.length;
  }

  _showMowingProgress(value) {
    const bar = this.ui["mowing-progress-bar"];
    const available = Number.isInteger(value);
    this.mowingDisplayedProgress = available ? value : null;
    this.ui["reset-progress"].hidden = !this.mowingSnapshot.can_reset_progress || !available || value === 0;
    bar.hidden = !available;
    if (available) bar.value = value;
    this.ui["mowing-progress-label"].textContent = available
      ? `${this.copy.mowingProgress} · ${value}%` : this.copy.progressUnavailable;
  }

  _scheduleMowingProgress() {
    clearTimeout(this.mowingProgressTimer);
    const snapshot = this.mowingSnapshot;
    if (!this.ui["mowing-dialog"].open || !Number.isInteger(snapshot?.progress_percent)) return;
    const sequence = this.sequence;
    const target = this.mowingTarget;
    const stillOpen = () => this.isConnected && this.ui["mowing-dialog"].open
      && sequence === this.sequence && snapshot === this.mowingSnapshot;
    this.mowingProgressTimer = setTimeout(async () => {
      if (!stillOpen()) return;
      if (!this.busy && document.visibilityState === "visible") {
        let progress;
        try {
          const status = await this._action("get_map_work_area_progress", {
            mission_id: snapshot.mission_id, feature_id: target.feature_id,
            ...(target.expected_installation_id === undefined ? {}
              : {expected_installation_id: target.expected_installation_id}),
          });
          progress = status.progress_percent;
        } catch {
          progress = null;
        }
        if (!stillOpen()) return;
        this._showMowingProgress(progress);
      }
      this._scheduleMowingProgress();
    }, MOWING_PROGRESS_INTERVAL_MS);
  }

  async _resetMowingProgress(expected) {
    if (this.busy || !this.mowingSnapshot.can_reset_progress || !Number.isInteger(expected) || expected <= 0) return;
    const snapshot = this.mowingSnapshot;
    const ui = this.ui;
    const note = ui["mowing-result"];
    this.busy = true;
    note.hidden = true;
    for (const control of ui["mowing-form"].elements) control.disabled = true;
    try {
      await this._action("reset_work_area_progress", {
        mission_id: snapshot.mission_id, map_context: this.mowingTarget, expected_progress: expected,
      }, false);
      this._showMowingProgress(0);
      note.textContent = this.copy.progressReset;
      note.dataset.error = "false";
    } catch (error) {
      note.textContent = error.message || this.copy.failed;
      note.dataset.error = "true";
    } finally {
      this.busy = false;
      for (const control of ui["mowing-form"].elements) control.disabled = false;
      note.hidden = false;
      this._scheduleMowingProgress();
    }
  }

  _renderMowingValue() {
    const ui = this.ui;
    const key = ui["mowing-setting"].value;
    const { settings, options } = this.mowingSnapshot;
    const value = settings[key];
    const resetPoint = ui["reset-stripe-point"];
    resetPoint.hidden = key !== "stripe_reference_point";
    if (key === "stripe_reference_point") {
      const inputs = ["x_mm", "y_mm"].map(coordinate => {
        const input = document.createElement("input");
        input.type = "number";
        input.name = coordinate;
        input.min = -2147483648;
        input.max = 2147483647;
        input.step = 1;
        input.required = true;
        input.value = String(value[coordinate]);
        input.setAttribute("aria-label", coordinate === "x_mm" ? "X (mm)" : "Y (mm)");
        return input;
      });
      ui["mowing-value-label"].textContent = "X / Y (mm)";
      ui["mowing-value"].replaceChildren(...inputs);
      return;
    }
    const choices = options?.[key];
    const isBoolean = typeof value === "boolean";
    const field = document.createElement(choices || isBoolean ? "select" : "input");
    let unit = "";
    if (choices) {
      field.append(...choices.map(choice => labeledOption(choice, this.copy.mowingLabels[choice] || choice)));
      if (!choices.includes(value)) {
        const current = labeledOption(value, this.copy.mowingLabels[value] || value);
        current.disabled = true;
        field.prepend(current);
      }
    } else if (isBoolean) {
      field.append(labeledOption("true", this.copy.on), labeledOption("false", this.copy.off));
    } else if (key === "area_name") {
      field.type = "text";
      field.maxLength = 31;
      field.required = true;
    } else {
      field.type = "number";
      field.required = true;
      if (key === "cutting_height") {
        const percent = settings.cutting_height_unit === "%";
        field.min = percent ? 0 : 1;
        field.max = percent ? 100 : 9;
        field.step = 1;
        unit = percent ? "%" : this.copy.level;
      } else if (key === "mowing_overlap" || key === "stripe_width") {
        field.min = key === "stripe_width" ? 100 : 0;
        field.max = key === "stripe_width" ? 8000 : 100;
        field.step = 1;
        unit = "mm";
      } else {
        field.min = -360;
        field.max = 360;
        field.step = 0.1;
        unit = "°";
      }
    }
    field.value = String(value);
    ui["mowing-value-label"].textContent = unit ? `${this.copy.mowingValue} (${unit})` : this.copy.mowingValue;
    ui["mowing-value"].replaceChildren(field);
  }

  async _saveMowing(resetStripePoint = false) {
    if (this.busy) return;
    const ui = this.ui;
    const key = ui["mowing-setting"].value;
    const snapshot = this.mowingSnapshot;
    if (!snapshot.editable.includes(key)) return;
    const field = ui["mowing-value"].firstElementChild;
    const expected = snapshot.settings[key];
    let value;
    if (key === "stripe_reference_point") {
      value = resetStripePoint ? null : Object.fromEntries(
        [...ui["mowing-value"].children].map(input => [input.name, input.valueAsNumber])
      );
      if (value && value.x_mm === expected.x_mm && value.y_mm === expected.y_mm) return;
    } else {
      value = typeof expected === "boolean" ? field.value === "true"
        : typeof expected === "number" ? field.valueAsNumber : key === "area_name" ? field.value.trim() : field.value;
      if (value === expected) return;
    }
    const note = ui["mowing-result"];
    const controls = ui["mowing-form"].elements;
    this.busy = true;
    note.hidden = true;
    for (const control of controls) control.disabled = true;
    try {
      const fresh = await this._action("set_map_work_area_mowing", {
        ...this.mowingTarget,
        expected_mission_id: snapshot.mission_id,
        expected_value: expected,
        change: { [key]: value },
      });
      if (key === "area_name" && this.selected?.id === this.mowingTarget.feature_id) {
        this.selected.name = fresh.name;
        this._listFeatures();
        this._draw();
      }
      this._showMowing(fresh, key);
      this._scheduleMowingProgress();
      note.textContent = this.copy.saved;
      note.dataset.error = "false";
    } catch (error) {
      note.textContent = error.message || this.copy.failed;
      note.dataset.error = "true";
    } finally {
      note.hidden = false;
      this.busy = false;
      for (const control of controls) control.disabled = false;
      this._renderActions();
    }
  }

  async _startMappedMowing({secondary = false, minutes = null} = {}) {
    if (this.busy) return;
    const ui = this.ui;
    const snapshot = this.mowingSnapshot;
    const timed = minutes !== null;
    if (timed ? !snapshot.mowing_durations?.includes(minutes) : ui["mow-until-complete"].hidden) return;
    const service = timed ? "mow_for" : secondary ? "mow_secondary_area" : "mow_work_area_until_complete";
    const note = ui["mowing-result"];
    const controls = ui["mowing-form"].elements;
    this.busy = true;
    note.hidden = true;
    for (const control of controls) control.disabled = true;
    try {
      await this._action(service, {
        mission_id: snapshot.mission_id,
        map_context: this.mowingTarget,
        ...(timed ? { minutes } : {}),
        ...(secondary ? { expected_pattern: snapshot.secondary_mowing } : {}),
      }, false);
      note.textContent = this.copy.mowingRequested;
      note.dataset.error = "false";
    } catch (error) {
      note.textContent = error.message || this.copy.failed;
      note.dataset.error = "true";
    } finally {
      note.hidden = false;
      this.busy = false;
      for (const control of controls) control.disabled = false;
      this._renderActions();
    }
  }

  async _openSchedule() {
    if (this.busy || this.ui.schedule.hidden) return;
    const sequence = this.sequence;
    const target = { feature_id: this.selected.id, ...this._mapRevision() };
    this.busy = true;
    this._renderActions();
    this._status(this.copy.loading);
    try {
      const schedule = await this._action("get_work_area_schedule", target);
      if (!this.isConnected || sequence !== this.sequence) return;
      this.scheduleTarget = { ...target, expected_schedule_revision: schedule.revision };
      this.ui["schedule-title"].textContent = `${this.copy.schedule} · ${schedule.name}`;
      this.ui["schedule-zone"].textContent = schedule.time_zone;
      this.ui["schedule-list"].replaceChildren();
      this.ui["schedule-empty"].hidden = Boolean(schedule.intervals.length);
      this.ui["schedule-error"].hidden = true;
      for (const interval of schedule.intervals) this._addScheduleInterval(interval);
      this.ui["schedule-dialog"].showModal();
      this._status();
    } catch (error) {
      if (this.isConnected && sequence === this.sequence) this._status(error.message || this.copy.failed, true);
    } finally {
      if (this.isConnected && sequence === this.sequence) {
        this.busy = false;
        this._renderActions();
      }
    }
  }

  _addScheduleInterval(interval = { start: "09:00:00", duration_seconds: 10800, weekdays: [] }) {
    const row = document.createElement("fieldset");
    row.className = "schedule-interval";
    const clocks = document.createElement("div");
    clocks.className = "actions";
    const end = (clockSeconds(interval.start) + interval.duration_seconds) % DAY_SECONDS;
    for (const [label, value] of [[this.copy.scheduleStart, interval.start], [this.copy.scheduleEnd, clockLabel(end)]]) {
      const wrapper = document.createElement("label");
      const input = document.createElement("input");
      input.type = "time";
      input.step = "1";
      input.required = true;
      input.value = value;
      wrapper.append(label, input);
      clocks.append(wrapper);
    }
    const days = document.createElement("div");
    days.className = "schedule-days";
    for (const [index, day] of WEEKDAYS.entries()) {
      const wrapper = document.createElement("label");
      const checkbox = document.createElement("input");
      checkbox.type = "checkbox";
      checkbox.value = day;
      checkbox.checked = interval.weekdays.includes(day);
      wrapper.append(checkbox, this.copy.scheduleDays[index]);
      days.append(wrapper);
    }
    const remove = document.createElement("button");
    remove.type = "button";
    remove.textContent = this.copy.removeInterval;
    remove.addEventListener("click", () => {
      row.remove();
      this.ui["schedule-empty"].hidden = Boolean(this.ui["schedule-list"].childElementCount);
    });
    row.append(clocks, days, remove);
    this.ui["schedule-list"].append(row);
    this.ui["schedule-empty"].hidden = true;
  }

  async _saveSchedule() {
    if (this.busy) return;
    const ui = this.ui;
    const errorText = ui["schedule-error"];
    const intervals = [];
    for (const row of ui["schedule-list"].children) {
      const [start, end] = [...row.querySelectorAll("input[type=time]")].map(input => input.value);
      const weekdays = [...row.querySelectorAll("input:checked")].map(input => input.value);
      if (!weekdays.length) {
        errorText.textContent = this.copy.noWeekdays;
        errorText.hidden = false;
        return;
      }
      const seconds = (clockSeconds(end) - clockSeconds(start) + DAY_SECONDS) % DAY_SECONDS;
      intervals.push({ start, duration_seconds: seconds || DAY_SECONDS, weekdays });
    }
    this.busy = true;
    errorText.hidden = true;
    const controls = ui["schedule-form"].elements;
    for (const control of controls) control.disabled = true;
    try {
      await this._action("replace_work_area_schedule", { ...this.scheduleTarget, intervals });
      ui["schedule-dialog"].close();
      this._status(this.copy.saved);
    } catch (error) {
      errorText.textContent = error.message || this.copy.failed;
      errorText.hidden = false;
    } finally {
      this.busy = false;
      for (const control of controls) control.disabled = false;
      this._renderActions();
    }
  }

  _fit() {
    let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
    for (const shape of [...this.features, ...this.background]) {
      for (const point of shape.points) {
        minX = Math.min(minX, point.x_mm);
        maxX = Math.max(maxX, point.x_mm);
        minY = Math.min(minY, point.y_mm);
        maxY = Math.max(maxY, point.y_mm);
      }
    }
    this.zoom = 1;
    this.center = Number.isFinite(minX)
      ? { x_mm: (minX + maxX) / 2, y_mm: (minY + maxY) / 2 }
      : { x_mm: this.pose?.x_mm ?? 0, y_mm: this.pose?.y_mm ?? 0 };
    this.extent = Number.isFinite(minX)
      ? { width: Math.max(3000, maxX - minX), height: Math.max(3000, maxY - minY) }
      : { width: 30000, height: 22000 };
  }

  _toCanvas({ x_mm, y_mm }) {
    const { width, height, scale } = this.view;
    return { x: width / 2 + (x_mm - this.center.x_mm) * scale,
      y: height / 2 - (y_mm - this.center.y_mm) * scale };
  }

  _fromCanvas(x, y) {
    const { width, height, scale } = this.view;
    return { x_mm: Math.round(this.center.x_mm + (x - width / 2) / scale),
      y_mm: Math.round(this.center.y_mm - (y - height / 2) / scale) };
  }

  _pointerDown(event) {
    if (this.busy || this.drag || this.dockingPreview || !this.view || event.button !== 0) return;
    const rect = this.canvas.getBoundingClientRect();
    const x = event.clientX - rect.left, y = event.clientY - rect.top;
    if (this.draft?.mode === "settings") return;
    if (this.draft) {
      const index = this.draft.points.findIndex(point => {
        const node = this._toCanvas(point);
        return Math.hypot(node.x - x, node.y - y) <= 12;
      });
      if (index >= 0) {
        this.drag = { id: event.pointerId, index, points: this.draft.points };
        this.canvas.setPointerCapture(event.pointerId);
      } else if (this.draft.type === "rewilding_zone" && this.draft.points.length >= 3
        && containsPoint(this.draft.points.map(point => this._toCanvas(point)), x, y, false)) {
        this.drag = { id: event.pointerId, origin: this._fromCanvas(x, y), points: this.draft.points };
        this.canvas.setPointerCapture(event.pointerId);
      } else {
        this._addPoint(this._fromCanvas(x, y));
      }
      if (this.drag) this._renderActions();
      return;
    }
    const feature = this.features.findLast(feature => containsPoint(
      feature.points.map(point => this._toCanvas(point)), x, y,
      LINE_TYPES.has(feature.type) || feature.geometry_type === "polyline"));
    this._select(feature || null);
  }

  _pointerMove(event) {
    if (this.busy || !this.draft || this.drag?.id !== event.pointerId) return;
    const rect = this.canvas.getBoundingClientRect();
    const position = this._fromCanvas(event.clientX - rect.left, event.clientY - rect.top);
    if (this.drag.origin) {
      const dx = position.x_mm - this.drag.origin.x_mm;
      const dy = position.y_mm - this.drag.origin.y_mm;
      this.draft.points = this.drag.points.map(point => ({ x_mm: point.x_mm + dx, y_mm: point.y_mm + dy }));
    } else {
      const points = this.drag.points.slice();
      points[this.drag.index] = position;
      this.draft.points = points;
    }
    this._draw();
  }

  _draw() {
    const { width, height } = this.canvas.getBoundingClientRect();
    if (!width || !height || !this.context) return;
    const pixelRatio = window.devicePixelRatio || 1;
    const pixelWidth = Math.round(width * pixelRatio);
    const pixelHeight = Math.round(height * pixelRatio);
    if (this.canvas.width !== pixelWidth) this.canvas.width = pixelWidth;
    if (this.canvas.height !== pixelHeight) this.canvas.height = pixelHeight;
    const ctx = this.context;
    ctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
    ctx.clearRect(0, 0, width, height);
    const scale = Math.min((width - 48) / this.extent.width, (height - 48) / this.extent.height) * this.zoom;
    if (scale <= 0) return;
    this.view = { width, height, scale };
    this._drawGrid();
    for (const feature of this.background) this._drawShape(feature, false, true);
    for (const feature of this.features) {
      if (feature !== this.selected) this._drawShape(feature);
    }
    if (this.selected) this._drawShape(this.selected, true, Boolean(this.draft?.mode === "geometry"));
    if (this.draft && this.draft.mode !== "settings") {
      const feature = { ...this.draft, enabled: true };
      this._drawShape(feature, true);
      ctx.fillStyle = "#fff";
      ctx.strokeStyle = COLORS[feature.type] || COLORS.work_area;
      ctx.lineWidth = 2;
      for (const point of feature.points.filter(point => Number.isInteger(point.x_mm) && Number.isInteger(point.y_mm))) {
        const { x, y } = this._toCanvas(point);
        ctx.beginPath();
        ctx.arc(x, y, 5, 0, Math.PI * 2);
        ctx.fill();
        ctx.stroke();
      }
    }
    if (this.pose) {
      const { x, y } = this._toCanvas(this.pose);
      ctx.fillStyle = "#116c84";
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 2;
      ctx.beginPath();
      ctx.arc(x, y, 5, 0, Math.PI * 2);
      ctx.fill();
      ctx.stroke();
      ctx.fillStyle = getComputedStyle(this).getPropertyValue("--muted").trim() || "#516359";
      ctx.font = "12px system-ui, sans-serif";
      ctx.fillText(this.copy.active, x + 10, y - 7);
    }
  }

  _drawGrid() {
    const ctx = this.context;
    const { width, height, scale } = this.view;
    const nominal = 70 / scale;
    const units = 10 ** Math.floor(Math.log10(nominal));
    const spacing = [1, 2, 5, 10].find(multiplier => multiplier * units >= nominal) * units;
    const step = spacing * scale;
    const origin = this._toCanvas({ x_mm: 0, y_mm: 0 });
    const mod = (offset, size) => ((offset % size) + size) % size;
    ctx.strokeStyle = getComputedStyle(this).getPropertyValue("--line").trim() || "#dce3de";
    ctx.lineWidth = 1;
    ctx.beginPath();
    for (let x = mod(origin.x, step); x < width; x += step) { ctx.moveTo(x, 0); ctx.lineTo(x, height); }
    for (let y = mod(origin.y, step); y < height; y += step) { ctx.moveTo(0, y); ctx.lineTo(width, y); }
    ctx.stroke();
    this.ui.scale.style.width = `${step}px`;
    this.ui.scale.textContent = `${spacing / 1000} ${this.copy.metre}`;
  }

  _drawShape(feature, highlighted = false, background = false) {
    const points = feature.points.filter(point => Number.isInteger(point.x_mm) && Number.isInteger(point.y_mm));
    if (points.length < 2) return;
    const ctx = this.context;
    const line = LINE_TYPES.has(feature.type) || feature.geometry_type === "polyline";
    const color = COLORS[feature.type] || COLORS.unknown;
    ctx.save();
    ctx.strokeStyle = color;
    ctx.lineWidth = highlighted ? 3 : 1.5;
    if (!feature.enabled) ctx.setLineDash([5, 5]);
    ctx.beginPath();
    for (const [index, point] of points.entries()) {
      const { x, y } = this._toCanvas(point);
      if (index === 0) ctx.moveTo(x, y);
      else ctx.lineTo(x, y);
    }
    if (!line && points.length >= 3) {
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.globalAlpha = background ? 0.07 : highlighted ? 0.22 : 0.13;
      ctx.fill();
    }
    ctx.globalAlpha = background ? 0.4 : feature.enabled ? 1 : 0.55;
    ctx.stroke();
    ctx.restore();
  }
}

if (!customElements.get("automower-ble-maps")) customElements.define("automower-ble-maps", AutomowerMaps);
