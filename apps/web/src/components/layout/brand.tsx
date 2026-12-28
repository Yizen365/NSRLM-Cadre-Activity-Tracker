export function Brand() {
  return (
    <div className="flex items-center gap-3">
      <div className="flex size-9 shrink-0 items-center justify-center">
        <img
          src="/nsrlm-logo.png"
          alt="NSRLM logo"
          className="size-full object-contain"
        />
      </div>
      <span className="flex flex-col leading-tight">
        <span className="font-bold">NSRLM</span>
        <span className="text-xs text-muted">Cadre Activity Tracker</span>
      </span>
    </div>
  );
}
