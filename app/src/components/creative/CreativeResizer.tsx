import React, { useState, useRef, useCallback, useEffect } from 'react';
import { Upload, Download, Image as ImageIcon, X, ZoomIn, ZoomOut, Info, Star, Ruler } from 'lucide-react';
import { Card } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { findIABMatches, type IABSize } from './iabSizes';

interface SizeOption {
  width: number;
  height: number;
  label: string;
  type: 'upscale' | 'downscale' | 'original';
  factor: string;
}

const USAGE_KEY = 'prog-pulse-resize-count';

function getUsageCount(): number {
  try {
    return parseInt(localStorage.getItem(USAGE_KEY) || '0', 10);
  } catch {
    return 0;
  }
}

function incrementUsage(): number {
  const next = getUsageCount() + 1;
  try {
    localStorage.setItem(USAGE_KEY, String(next));
  } catch {}
  return next;
}

function gcd(a: number, b: number): number {
  return b === 0 ? a : gcd(b, a % b);
}

function getDivisors(n: number): number[] {
  const divs: number[] = [];
  for (let i = 2; i <= n; i++) {
    if (n % i === 0) divs.push(i);
  }
  return divs;
}

function generateSizeOptions(w: number, h: number): SizeOption[] {
  const options: SizeOption[] = [];
  const g = gcd(w, h);
  const divisors = getDivisors(g);

  // Downscales
  for (const d of divisors) {
    const nw = w / d;
    const nh = h / d;
    if (nw >= 1 && nh >= 1) {
      options.push({
        width: nw,
        height: nh,
        label: `${nw} × ${nh}`,
        type: 'downscale',
        factor: `÷${d}`,
      });
    }
  }

  options.reverse(); // smallest first for downscales, then we'll sort

  // Original
  options.push({
    width: w,
    height: h,
    label: `${w} × ${h}`,
    type: 'original',
    factor: '1×',
  });

  // Upscales
  for (let m = 2; m <= 4; m++) {
    const nw = w * m;
    const nh = h * m;
    if (nw <= 8192 && nh <= 8192) {
      options.push({
        width: nw,
        height: nh,
        label: `${nw} × ${nh}`,
        type: 'upscale',
        factor: `${m}×`,
      });
    }
  }

  return options;
}

function estimateFileSize(w: number, h: number): string {
  // Rough PNG estimate: ~4 bytes per pixel * compression ratio ~0.5
  const bytes = w * h * 4 * 0.5;
  if (bytes < 1024) return `${Math.round(bytes)} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export const CreativeResizer = () => {
  const [mode, setMode] = useState<'upload' | 'manual'>('upload');
  const [image, setImage] = useState<HTMLImageElement | null>(null);
  const [imageSrc, setImageSrc] = useState<string | null>(null);
  const [fileName, setFileName] = useState('');
  const [originalSize, setOriginalSize] = useState({ w: 0, h: 0 });
  const [sizeOptions, setSizeOptions] = useState<SizeOption[]>([]);
  const [selectedOption, setSelectedOption] = useState<SizeOption | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [usageCount, setUsageCount] = useState(getUsageCount);
  const [isResizing, setIsResizing] = useState(false);
  const [manualWidth, setManualWidth] = useState('');
  const [manualHeight, setManualHeight] = useState('');
  const [customWidth, setCustomWidth] = useState('');
  const [customHeight, setCustomHeight] = useState('');
  const fileInputRef = useRef<HTMLInputElement>(null);
  const canvasRef = useRef<HTMLCanvasElement>(null);

  const applyManualDimensions = useCallback(() => {
    const w = parseInt(manualWidth, 10);
    const h = parseInt(manualHeight, 10);
    if (w > 0 && h > 0 && w <= 8192 && h <= 8192) {
      setOriginalSize({ w, h });
      setSizeOptions(generateSizeOptions(w, h));
      setSelectedOption(null);
    } else {
      setSizeOptions([]);
      setSelectedOption(null);
    }
  }, [manualWidth, manualHeight]);

  useEffect(() => {
    if (mode === 'manual') applyManualDimensions();
  }, [mode, applyManualDimensions]);

  const handleFile = useCallback((file: File) => {
    if (!file.type.match(/^image\/(png|jpeg|webp)$/)) return;
    setFileName(file.name);
    const reader = new FileReader();
    reader.onload = (e) => {
      const img = new window.Image();
      img.onload = () => {
        setImage(img);
        setImageSrc(e.target?.result as string);
        setOriginalSize({ w: img.naturalWidth, h: img.naturalHeight });
        const opts = generateSizeOptions(img.naturalWidth, img.naturalHeight);
        setSizeOptions(opts);
        setSelectedOption(null);
      };
      img.src = e.target?.result as string;
    };
    reader.readAsDataURL(file);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
    const file = e.dataTransfer.files[0];
    if (file) handleFile(file);
  }, [handleFile]);

  const handleResize = useCallback((targetWidth?: number, targetHeight?: number) => {
    if (!image || !canvasRef.current) return;
    const w = targetWidth ?? selectedOption?.width;
    const h = targetHeight ?? selectedOption?.height;
    if (!w || !h) return;
    setIsResizing(true);

    requestAnimationFrame(() => {
      const canvas = canvasRef.current!;
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d')!;
      ctx.imageSmoothingEnabled = false;
      ctx.drawImage(image, 0, 0, w, h);

      canvas.toBlob((blob) => {
        if (!blob) return;
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        const baseName = fileName.replace(/\.[^.]+$/, '');
        a.download = `${baseName}_${w}x${h}.png`;
        a.click();
        URL.revokeObjectURL(url);
        setUsageCount(incrementUsage());
        setIsResizing(false);
      }, 'image/png');
    });
  }, [image, selectedOption, fileName]);

  const handleCustomResize = useCallback(() => {
    const w = parseInt(customWidth, 10);
    const h = parseInt(customHeight, 10);
    if (w > 0 && h > 0 && w <= 8192 && h <= 8192) {
      handleResize(w, h);
    }
  }, [customWidth, customHeight, handleResize]);

  const clearImage = () => {
    setImage(null);
    setImageSrc(null);
    setFileName('');
    setOriginalSize({ w: 0, h: 0 });
    setSizeOptions([]);
    setSelectedOption(null);
    setCustomWidth('');
    setCustomHeight('');
  };

  const switchMode = (newMode: 'upload' | 'manual') => {
    clearImage();
    setManualWidth('');
    setManualHeight('');
    setMode(newMode);
  };

  const hasDimensions = originalSize.w > 0 && originalSize.h > 0;

  return (
    <div className="animate-fade-in">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h2 className="text-2xl font-bold text-foreground flex items-center gap-2">
            <ImageIcon className="w-6 h-6 text-primary" />
            Creative Resizer
          </h2>
          <p className="text-sm text-muted-foreground mt-1">
            Lossless image resize — everything runs in your browser, nothing is uploaded.
          </p>
        </div>
        <Badge variant="secondary" className="text-xs">
          {usageCount.toLocaleString()} resize{usageCount !== 1 ? 's' : ''} so far
        </Badge>
      </div>

      <div className="inline-flex items-center gap-1.5 text-xs text-muted-foreground bg-secondary/50 px-3 py-1.5 rounded-full mb-4">
        <Info className="w-3 h-3" />
        100% browser-based · No data leaves your device · PNG lossless output
      </div>

      {/* Mode Toggle */}
      <div className="flex gap-2 mb-6">
        <Button
          variant={mode === 'upload' ? 'default' : 'outline'}
          size="sm"
          onClick={() => {
            if (mode === 'upload' && !image) {
              fileInputRef.current?.click();
            } else {
              switchMode('upload');
            }
          }}
          className="gap-1.5"
        >
          <Upload className="w-3.5 h-3.5" />
          Upload Image
        </Button>
        <Button
          variant={mode === 'manual' ? 'default' : 'outline'}
          size="sm"
          onClick={() => switchMode('manual')}
          className="gap-1.5"
        >
          <Ruler className="w-3.5 h-3.5" />
          Enter Dimensions
        </Button>
      </div>

      {mode === 'manual' ? (
        /* Manual Dimension Input */
        <div className="space-y-6">
          <Card className="bg-card border-border p-6">
            <h3 className="text-sm font-semibold text-foreground mb-3">Custom Dimensions</h3>
            <div className="flex items-center gap-3">
              <div className="flex-1">
                <label className="text-xs text-muted-foreground mb-1 block">Width (px)</label>
                <input
                  type="number"
                  min="1"
                  max="8192"
                  placeholder="1920"
                  value={manualWidth}
                  onChange={(e) => setManualWidth(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                />
              </div>
              <span className="text-muted-foreground font-medium mt-5">×</span>
              <div className="flex-1">
                <label className="text-xs text-muted-foreground mb-1 block">Height (px)</label>
                <input
                  type="number"
                  min="1"
                  max="8192"
                  placeholder="1080"
                  value={manualHeight}
                  onChange={(e) => setManualHeight(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                />
              </div>
            </div>
            {hasDimensions && (
              <p className="text-xs text-muted-foreground mt-3">
                Showing lossless sizes for {originalSize.w} × {originalSize.h}px — no download available without an image.
              </p>
            )}
          </Card>

          {hasDimensions && sizeOptions.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-foreground mb-3">Valid Lossless Sizes</h3>
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
                {sizeOptions.map((opt) => {
                  const iabMatches = findIABMatches(opt.width, opt.height);
                  return (
                    <div
                      key={`${opt.width}x${opt.height}`}
                      className={`flex flex-col px-4 py-3 rounded-xl border text-left text-sm ${
                        iabMatches.length > 0
                          ? 'border-primary/30 bg-primary/5 text-foreground'
                          : 'border-border bg-card text-muted-foreground'
                      }`}
                    >
                      <div className="flex items-center justify-between w-full">
                        <div className="flex items-center gap-2">
                          {opt.type === 'upscale' && <ZoomIn className="w-3.5 h-3.5 text-green-400" />}
                          {opt.type === 'downscale' && <ZoomOut className="w-3.5 h-3.5 text-amber-400" />}
                          {opt.type === 'original' && <ImageIcon className="w-3.5 h-3.5 text-primary" />}
                          <span className="font-medium">{opt.label}</span>
                        </div>
                        <Badge
                          variant="outline"
                          className={`text-[10px] px-1.5 ${
                            opt.type === 'upscale'
                              ? 'border-green-500/30 text-green-400'
                              : opt.type === 'downscale'
                              ? 'border-amber-500/30 text-amber-400'
                              : 'border-primary/30 text-primary'
                          }`}
                        >
                          {opt.factor}
                        </Badge>
                      </div>
                      {iabMatches.length > 0 && (
                        <div className="flex flex-wrap gap-1 mt-2">
                          {iabMatches.map((m, i) => (
                            <span
                              key={i}
                              className="inline-flex items-center gap-1 text-[10px] bg-primary/15 text-primary px-1.5 py-0.5 rounded-full font-medium"
                            >
                              <Star className="w-2.5 h-2.5" />
                              {m.category}: {m.name}
                            </span>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      ) : !image ? (
        /* Upload Zone */
        <Card
          className={`border-2 border-dashed transition-all cursor-pointer p-12 text-center ${
            isDragging
              ? 'border-primary bg-primary/5'
              : 'border-border hover:border-primary/50 bg-card'
          }`}
          onDragOver={(e) => { e.preventDefault(); setIsDragging(true); }}
          onDragLeave={() => setIsDragging(false)}
          onDrop={handleDrop}
          onClick={() => fileInputRef.current?.click()}
        >
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp"
            className="hidden"
            onChange={(e) => e.target.files?.[0] && handleFile(e.target.files[0])}
          />
          <div className="flex flex-col items-center gap-3">
            <div className="w-16 h-16 rounded-2xl bg-primary/10 flex items-center justify-center">
              <Upload className="w-8 h-8 text-primary" />
            </div>
            <div>
              <p className="text-foreground font-semibold text-lg">Drop your image here</p>
              <p className="text-muted-foreground text-sm mt-1">or click to browse · PNG, JPG, WEBP</p>
            </div>
          </div>
        </Card>
      ) : (
        /* Resize UI */
        <div className="space-y-6">
          {/* Preview + Info */}
          <Card className="bg-card border-border p-6">
            <div className="flex items-start justify-between mb-4">
              <div>
                <p className="text-sm font-medium text-foreground truncate max-w-xs">{fileName}</p>
                <p className="text-xs text-muted-foreground mt-0.5">
                  Original: {originalSize.w} × {originalSize.h}px · {estimateFileSize(originalSize.w, originalSize.h)}
                </p>
              </div>
              <Button variant="ghost" size="icon" onClick={clearImage} className="text-muted-foreground hover:text-foreground">
                <X className="w-4 h-4" />
              </Button>
            </div>
            <div className="bg-secondary/30 rounded-lg p-4 flex items-center justify-center max-h-64 overflow-hidden">
              <img
                src={imageSrc!}
                alt="Preview"
                className="max-h-56 max-w-full object-contain rounded"
                style={{ imageRendering: 'pixelated' }}
              />
            </div>
          </Card>

          {/* Size Options */}
          <div>
            <h3 className="text-sm font-semibold text-foreground mb-3">Select Target Size</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-2">
              {sizeOptions.map((opt) => {
                const isSelected = selectedOption?.width === opt.width && selectedOption?.height === opt.height;
                const iabMatches = findIABMatches(opt.width, opt.height);
                return (
                  <button
                    key={`${opt.width}x${opt.height}`}
                    onClick={() => setSelectedOption(opt)}
                    className={`flex flex-col px-4 py-3 rounded-xl border text-left transition-all text-sm ${
                      isSelected
                        ? 'border-primary bg-primary/10 text-foreground'
                        : iabMatches.length > 0
                        ? 'border-primary/30 bg-primary/5 hover:border-primary/60 text-foreground'
                        : 'border-border bg-card hover:border-primary/40 text-muted-foreground hover:text-foreground'
                    }`}
                  >
                    <div className="flex items-center justify-between w-full">
                      <div className="flex items-center gap-2">
                        {opt.type === 'upscale' && <ZoomIn className="w-3.5 h-3.5 text-green-400" />}
                        {opt.type === 'downscale' && <ZoomOut className="w-3.5 h-3.5 text-amber-400" />}
                        {opt.type === 'original' && <ImageIcon className="w-3.5 h-3.5 text-primary" />}
                        <span className="font-medium">{opt.label}</span>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-xs text-muted-foreground">{estimateFileSize(opt.width, opt.height)}</span>
                        <Badge
                          variant="outline"
                          className={`text-[10px] px-1.5 ${
                            opt.type === 'upscale'
                              ? 'border-green-500/30 text-green-400'
                              : opt.type === 'downscale'
                              ? 'border-amber-500/30 text-amber-400'
                              : 'border-primary/30 text-primary'
                          }`}
                        >
                          {opt.factor}
                        </Badge>
                      </div>
                    </div>
                    {iabMatches.length > 0 && (
                      <div className="flex flex-wrap gap-1 mt-2">
                        {iabMatches.map((m, i) => (
                          <span
                            key={i}
                            className="inline-flex items-center gap-1 text-[10px] bg-primary/15 text-primary px-1.5 py-0.5 rounded-full font-medium"
                          >
                            <Star className="w-2.5 h-2.5" />
                            {m.category}: {m.name}
                          </span>
                        ))}
                      </div>
                    )}
                  </button>
                );
              })}
            </div>

            {sizeOptions.length === 0 && (
              <p className="text-xs text-muted-foreground text-center py-4">
                No integer-divisor downscales available for this image dimension.
              </p>
            )}
          </div>

          {/* Custom Size Input */}
          <Card className="bg-card border-border p-6">
            <h3 className="text-sm font-semibold text-foreground mb-3">Custom Size</h3>
            <div className="flex items-end gap-3">
              <div className="flex-1">
                <label className="text-xs text-muted-foreground mb-1 block">Width (px)</label>
                <input
                  type="number"
                  min="1"
                  max="8192"
                  placeholder="e.g. 300"
                  value={customWidth}
                  onChange={(e) => setCustomWidth(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                />
              </div>
              <span className="text-muted-foreground font-medium pb-2">×</span>
              <div className="flex-1">
                <label className="text-xs text-muted-foreground mb-1 block">Height (px)</label>
                <input
                  type="number"
                  min="1"
                  max="8192"
                  placeholder="e.g. 250"
                  value={customHeight}
                  onChange={(e) => setCustomHeight(e.target.value)}
                  className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm ring-offset-background placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2"
                />
              </div>
              <Button
                onClick={handleCustomResize}
                disabled={!customWidth || !customHeight || isResizing || parseInt(customWidth) < 1 || parseInt(customHeight) < 1}
                className="bg-gradient-to-r from-primary to-purple-600 hover:opacity-90 text-white"
              >
                <Download className="w-4 h-4 mr-1" />
                Resize
              </Button>
            </div>
            <p className="text-xs text-muted-foreground mt-2">Enter any size up to 8192×8192px to resize and download.</p>
          </Card>

          {/* Download Button */}
          <Button
            onClick={() => handleResize()}
            disabled={!selectedOption || isResizing}
            className="w-full bg-gradient-to-r from-primary to-purple-600 hover:opacity-90 text-white py-6 text-base font-semibold rounded-xl"
          >
            <Download className="w-5 h-5 mr-2" />
            {isResizing
              ? 'Processing…'
              : selectedOption
              ? `Resize & Download (${selectedOption.width} × ${selectedOption.height})`
              : 'Select a size to download'}
          </Button>
        </div>
      )}

      {/* Hidden canvas */}
      <canvas ref={canvasRef} className="hidden" />
    </div>
  );
};
