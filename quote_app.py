"use client";

import React, { useMemo, useState } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Plus, Trash2, Calculator, Package, Settings, FileText } from "lucide-react";

type Material = {
  id: string;
  name: string;
  type: string;
  costPerUnit: number;
  unit: string;
  scrapFactor: number;
  notes: string;
};

type Coating = {
  id: string;
  name: string;
  costType: string;
  costPerPart: number;
  lotCharge: number;
  notes: string;
};

type WorkCenter = {
  id: string;
  name: string;
  laborRate: number;
  machineRate: number;
  overheadRate: number;
  defaultSetupMinutes: number;
  notes: string;
};

type Complexity = {
  id: string;
  name: string;
  setupAddMinutes: number;
  runAddMinutes: number;
  multiplier: number;
  notes: string;
};

type QuoteItem = {
  id: string;
  lineNumber: number;
  itemType: "Machined Part" | "Purchased Part" | "Assembly";
  partNumber: string;
  description: string;
  quantity: number;
  materialId: string;
  coatingId: string;
  workCenterId: string;
  complexityId: string;
  setupMinutes: number;
  runMinutes: number;
  machineMinutes: number;
  materialQty: number;
  notes: string;
};

type Quote = {
  id: string;
  quoteNumber: string;
  customerName: string;
  programName: string;
  revision: string;
  quoteDate: string;
  estimatorName: string;
  status: string;
  notes: string;
  items: QuoteItem[];
};

type ItemCost = {
  materialCost: number;
  coatingCost: number;
  setupCostPerUnit: number;
  laborCost: number;
  machineCost: number;
  baseUnitCost: number;
  unitCost: number;
  extendedCost: number;
};

const initialMaterials: Material[] = [
  { id: "mat1", name: "17-4 Stainless", type: "Bar Stock", costPerUnit: 4.25, unit: "lb", scrapFactor: 8, notes: "Default stainless material" },
  { id: "mat2", name: "6061 Aluminum", type: "Bar Stock", costPerUnit: 2.1, unit: "lb", scrapFactor: 5, notes: "General purpose aluminum" },
  { id: "mat3", name: "Titanium 6AL-4V", type: "Bar Stock", costPerUnit: 15.75, unit: "lb", scrapFactor: 10, notes: "Premium implant material" },
];

const initialCoatings: Coating[] = [
  { id: "coat1", name: "None", costType: "Per Part", costPerPart: 0, lotCharge: 0, notes: "No coating" },
  { id: "coat2", name: "Black Oxide", costType: "Per Part", costPerPart: 1.5, lotCharge: 0, notes: "Standard finish" },
  { id: "coat3", name: "Anodize", costType: "Per Part + Lot", costPerPart: 2.25, lotCharge: 75, notes: "Includes minimum lot charge" },
];

const initialWorkCenters: WorkCenter[] = [
  { id: "wc1", name: "CNC Mill", laborRate: 35, machineRate: 65, overheadRate: 20, defaultSetupMinutes: 30, notes: "General milling" },
  { id: "wc2", name: "CNC Lathe", laborRate: 34, machineRate: 60, overheadRate: 18, defaultSetupMinutes: 25, notes: "Turning operations" },
  { id: "wc3", name: "Assembly Bench", laborRate: 28, machineRate: 0, overheadRate: 10, defaultSetupMinutes: 10, notes: "Manual assembly" },
];

const initialComplexities: Complexity[] = [
  { id: "cx1", name: "Simple", setupAddMinutes: 0, runAddMinutes: 0, multiplier: 1.0, notes: "Basic geometry" },
  { id: "cx2", name: "Medium", setupAddMinutes: 15, runAddMinutes: 1, multiplier: 1.1, notes: "Moderate features" },
  { id: "cx3", name: "Complex", setupAddMinutes: 30, runAddMinutes: 3, multiplier: 1.25, notes: "Tight tolerance / many features" },
];

const initialQuotes: Quote[] = [
  {
    id: "q1",
    quoteNumber: "Q-1001",
    customerName: "Internal Demo",
    programName: "Spinal Rack",
    revision: "A",
    quoteDate: "2026-04-19",
    estimatorName: "Adam Francis",
    status: "Draft",
    notes: "Prototype quote",
    items: [
      {
        id: "qi1",
        lineNumber: 1,
        itemType: "Machined Part",
        partNumber: "TS-10001",
        description: "Cervical Rack Body",
        quantity: 25,
        materialId: "mat1",
        coatingId: "coat2",
        workCenterId: "wc1",
        complexityId: "cx2",
        setupMinutes: 30,
        runMinutes: 4,
        machineMinutes: 6,
        materialQty: 1.2,
        notes: "Initial demo line",
      },
    ],
  },
];

const emptyQuote = (): Quote => ({
  id: `q-${Date.now()}`,
  quoteNumber: "",
  customerName: "",
  programName: "",
  revision: "A",
  quoteDate: new Date().toISOString().slice(0, 10),
  estimatorName: "",
  status: "Draft",
  notes: "",
  items: [],
});

const emptyItem = (lineNumber = 1): QuoteItem => ({
  id: `qi-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
  lineNumber,
  itemType: "Machined Part",
  partNumber: "",
  description: "",
  quantity: 1,
  materialId: "mat1",
  coatingId: "coat1",
  workCenterId: "wc1",
  complexityId: "cx1",
  setupMinutes: 30,
  runMinutes: 1,
  machineMinutes: 1,
  materialQty: 1,
  notes: "",
});

function money(value: number) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(Number(value || 0));
}

function calcItemCost(
  item: QuoteItem,
  materials: Material[],
  coatings: Coating[],
  workCenters: WorkCenter[],
  complexities: Complexity[]
): ItemCost {
  const material = materials.find((m) => m.id === item.materialId);
  const coating = coatings.find((c) => c.id === item.coatingId);
  const workCenter = workCenters.find((w) => w.id === item.workCenterId);
  const complexity = complexities.find((c) => c.id === item.complexityId);

  if (!material || !coating || !workCenter || !complexity) {
    return {
      materialCost: 0,
      coatingCost: 0,
      setupCostPerUnit: 0,
      laborCost: 0,
      machineCost: 0,
      baseUnitCost: 0,
      unitCost: 0,
      extendedCost: 0,
    };
  }

  const qty = Math.max(Number(item.quantity) || 0, 1);
  const materialQty = Number(item.materialQty) || 0;
  const scrapFactor = Number(material.scrapFactor) || 0;
  const setupMinutes = (Number(item.setupMinutes) || 0) + (Number(complexity.setupAddMinutes) || 0);
  const runMinutes = (Number(item.runMinutes) || 0) + (Number(complexity.runAddMinutes) || 0);
  const machineMinutes = Number(item.machineMinutes) || 0;

  const materialCost = material.costPerUnit * materialQty * (1 + scrapFactor / 100);
  const coatingCost = (Number(coating.costPerPart) || 0) + ((Number(coating.lotCharge) || 0) / qty);
  const setupCostPerUnit = ((workCenter.overheadRate * setupMinutes) / 60) / qty;
  const laborCost = (workCenter.laborRate * runMinutes) / 60;
  const machineCost = (workCenter.machineRate * machineMinutes) / 60;

  const baseUnitCost = materialCost + coatingCost + setupCostPerUnit + laborCost + machineCost;
  const unitCost = baseUnitCost * (Number(complexity.multiplier) || 1);
  const extendedCost = unitCost * qty;

  return {
    materialCost,
    coatingCost,
    setupCostPerUnit,
    laborCost,
    machineCost,
    baseUnitCost,
    unitCost,
    extendedCost,
  };
}

function QuoteItemEditor({
  item,
  onChange,
  onDelete,
  materials,
  coatings,
  workCenters,
  complexities,
}: {
  item: QuoteItem;
  onChange: (item: QuoteItem) => void;
  onDelete: () => void;
  materials: Material[];
  coatings: Coating[];
  workCenters: WorkCenter[];
  complexities: Complexity[];
}) {
  const cost = calcItemCost(item, materials, coatings, workCenters, complexities);
  const selectedMaterial = materials.find((m) => m.id === item.materialId);

  const update = <K extends keyof QuoteItem>(field: K, value: QuoteItem[K]) => {
    onChange({ ...item, [field]: value });
  };

  return (
    <Card className="rounded-2xl border-slate-200 shadow-sm">
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between gap-3">
          <div>
            <CardTitle className="text-lg">Line {item.lineNumber}</CardTitle>
            <div className="text-sm text-slate-500">{item.itemType}</div>
          </div>
          <Button variant="outline" size="icon" onClick={onDelete}>
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div>
            <Label>Item Type</Label>
            <Select value={item.itemType} onValueChange={(v) => update("itemType", v as QuoteItem["itemType"])}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                <SelectItem value="Machined Part">Machined Part</SelectItem>
                <SelectItem value="Purchased Part">Purchased Part</SelectItem>
                <SelectItem value="Assembly">Assembly</SelectItem>
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label>Part Number</Label>
            <Input value={item.partNumber} onChange={(e) => update("partNumber", e.target.value)} />
          </div>
          <div>
            <Label>Description</Label>
            <Input value={item.description} onChange={(e) => update("description", e.target.value)} />
          </div>
          <div>
            <Label>Quantity</Label>
            <Input type="number" value={item.quantity} onChange={(e) => update("quantity", Number(e.target.value))} />
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div>
            <Label>Material</Label>
            <Select value={item.materialId} onValueChange={(v) => update("materialId", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {materials.map((m) => (
                  <SelectItem key={m.id} value={m.id}>{m.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label>Coating</Label>
            <Select value={item.coatingId} onValueChange={(v) => update("coatingId", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {coatings.map((c) => (
                  <SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label>Work Center</Label>
            <Select value={item.workCenterId} onValueChange={(v) => update("workCenterId", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {workCenters.map((w) => (
                  <SelectItem key={w.id} value={w.id}>{w.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div>
            <Label>Complexity</Label>
            <Select value={item.complexityId} onValueChange={(v) => update("complexityId", v)}>
              <SelectTrigger><SelectValue /></SelectTrigger>
              <SelectContent>
                {complexities.map((c) => (
                  <SelectItem key={c.id} value={c.id}>{c.name}</SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <div>
            <Label>Setup Minutes</Label>
            <Input type="number" value={item.setupMinutes} onChange={(e) => update("setupMinutes", Number(e.target.value))} />
          </div>
          <div>
            <Label>Run Minutes</Label>
            <Input type="number" value={item.runMinutes} onChange={(e) => update("runMinutes", Number(e.target.value))} />
          </div>
          <div>
            <Label>Machine Minutes</Label>
            <Input type="number" value={item.machineMinutes} onChange={(e) => update("machineMinutes", Number(e.target.value))} />
          </div>
          <div>
            <Label>Material Qty ({selectedMaterial?.unit || "unit"})</Label>
            <Input type="number" step="0.01" value={item.materialQty} onChange={(e) => update("materialQty", Number(e.target.value))} />
          </div>
        </div>

        <div>
          <Label>Notes</Label>
          <Textarea value={item.notes} onChange={(e) => update("notes", e.target.value)} rows={2} />
        </div>

        <Separator />

        <div className="grid grid-cols-2 gap-3 md:grid-cols-3 xl:grid-cols-6">
          <Card className="rounded-2xl"><CardContent className="p-4"><div className="text-xs text-slate-500">Material</div><div className="text-lg font-semibold">{money(cost.materialCost)}</div></CardContent></Card>
          <Card className="rounded-2xl"><CardContent className="p-4"><div className="text-xs text-slate-500">Coating</div><div className="text-lg font-semibold">{money(cost.coatingCost)}</div></CardContent></Card>
          <Card className="rounded-2xl"><CardContent className="p-4"><div className="text-xs text-slate-500">Setup / Unit</div><div className="text-lg font-semibold">{money(cost.setupCostPerUnit)}</div></CardContent></Card>
          <Card className="rounded-2xl"><CardContent className="p-4"><div className="text-xs text-slate-500">Labor</div><div className="text-lg font-semibold">{money(cost.laborCost)}</div></CardContent></Card>
          <Card className="rounded-2xl"><CardContent className="p-4"><div className="text-xs text-slate-500">Machine</div><div className="text-lg font-semibold">{money(cost.machineCost)}</div></CardContent></Card>
          <Card className="rounded-2xl bg-slate-900 text-white"><CardContent className="p-4"><div className="text-xs text-slate-300">Unit Cost</div><div className="text-xl font-semibold">{money(cost.unitCost)}</div></CardContent></Card>
        </div>
      </CardContent>
    </Card>
  );
}

function EditableTable<T extends { id: string }>({
  title,
  rows,
  columns,
  onChange,
}: {
  title: string;
  rows: T[];
  columns: { key: keyof T; label: string; type?: "text" | "number" }[];
  onChange: (rows: T[]) => void;
}) {
  return (
    <Card className="rounded-2xl border-slate-200 shadow-sm">
      <CardHeader>
        <CardTitle>{title}</CardTitle>
      </CardHeader>
      <CardContent>
        <div className="overflow-auto">
          <Table>
            <TableHeader>
              <TableRow>
                {columns.map((col) => (
                  <TableHead key={String(col.key)}>{col.label}</TableHead>
                ))}
              </TableRow>
            </TableHeader>
            <TableBody>
              {rows.map((row) => (
                <TableRow key={row.id}>
                  {columns.map((col) => (
                    <TableCell key={String(col.key)}>
                      <Input
                        type={col.type || "text"}
                        value={String(row[col.key] ?? "")}
                        onChange={(e) => {
                          const value = col.type === "number" ? Number(e.target.value) : e.target.value;
                          onChange(rows.map((r) => (r.id === row.id ? ({ ...r, [col.key]: value } as T) : r)));
                        }}
                      />
                    </TableCell>
                  ))}
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </CardContent>
    </Card>
  );
}

export default function Page() {
  const [materials, setMaterials] = useState<Material[]>(initialMaterials);
  const [coatings, setCoatings] = useState<Coating[]>(initialCoatings);
  const [workCenters, setWorkCenters] = useState<WorkCenter[]>(initialWorkCenters);
  const [complexities, setComplexities] = useState<Complexity[]>(initialComplexities);
  const [quotes, setQuotes] = useState<Quote[]>(initialQuotes);
  const [selectedQuoteId, setSelectedQuoteId] = useState(initialQuotes[0].id);

  const selectedQuote = quotes.find((q) => q.id === selectedQuoteId) || quotes[0];

  const quoteTotals = useMemo(() => {
    if (!selectedQuote) return { total: 0, unitAverage: 0 };

    const costs = selectedQuote.items.map((item) =>
      calcItemCost(item, materials, coatings, workCenters, complexities)
    );

    const total = costs.reduce((sum, c) => sum + c.extendedCost, 0);
    const totalQty = selectedQuote.items.reduce((sum, item) => sum + Math.max(Number(item.quantity) || 0, 1), 0);
    const unitAverage = totalQty > 0 ? total / totalQty : 0;

    return { total, unitAverage };
  }, [selectedQuote, materials, coatings, workCenters, complexities]);

  const updateSelectedQuote = (updates: Partial<Quote>) => {
    setQuotes((current) => current.map((q) => (q.id === selectedQuoteId ? { ...q, ...updates } : q)));
  };

  const updateItem = (itemId: string, nextItem: QuoteItem) => {
    setQuotes((current) =>
      current.map((q) => {
        if (q.id !== selectedQuoteId) return q;
        return {
          ...q,
          items: q.items.map((item) => (item.id === itemId ? nextItem : item)),
        };
      })
    );
  };

  const addItem = () => {
    const lineNumber = (selectedQuote?.items.length || 0) + 1;
    updateSelectedQuote({ items: [...(selectedQuote?.items || []), emptyItem(lineNumber)] });
  };

  const deleteItem = (itemId: string) => {
    updateSelectedQuote({
      items: (selectedQuote?.items || [])
        .filter((item) => item.id !== itemId)
        .map((item, index) => ({ ...item, lineNumber: index + 1 })),
    });
  };

  const createNewQuote = () => {
    const newQuote = emptyQuote();
    setQuotes((current) => [newQuote, ...current]);
    setSelectedQuoteId(newQuote.id);
  };

  return (
    <div className="min-h-screen bg-slate-50 p-6">
      <div className="mx-auto max-w-7xl space-y-6">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <h1 className="text-3xl font-semibold tracking-tight">Internal Manufacturing Quote App</h1>
            <p className="mt-1 text-slate-600">
              Prototype for quoting machined components and assemblies using global default rates.
            </p>
          </div>
          <div className="flex gap-3">
            <Button onClick={createNewQuote} className="rounded-2xl">
              <Plus className="mr-2 h-4 w-4" />
              New Quote
            </Button>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          <Card className="rounded-2xl">
            <CardContent className="p-5">
              <div className="text-sm text-slate-500">Active Quote</div>
              <div className="mt-1 text-2xl font-semibold">{selectedQuote?.quoteNumber || "New Draft"}</div>
            </CardContent>
          </Card>
          <Card className="rounded-2xl">
            <CardContent className="p-5">
              <div className="text-sm text-slate-500">Line Items</div>
              <div className="mt-1 text-2xl font-semibold">{selectedQuote?.items.length || 0}</div>
            </CardContent>
          </Card>
          <Card className="rounded-2xl bg-slate-900 text-white">
            <CardContent className="p-5">
              <div className="text-sm text-slate-300">Quote Total</div>
              <div className="mt-1 text-2xl font-semibold">{money(quoteTotals.total)}</div>
            </CardContent>
          </Card>
        </div>

        <Tabs defaultValue="quotes" className="space-y-4">
          <TabsList className="grid w-full grid-cols-3 rounded-2xl">
            <TabsTrigger value="quotes"><FileText className="mr-2 h-4 w-4" />Quotes</TabsTrigger>
            <TabsTrigger value="calculator"><Calculator className="mr-2 h-4 w-4" />Calculator</TabsTrigger>
            <TabsTrigger value="settings"><Settings className="mr-2 h-4 w-4" />Settings</TabsTrigger>
          </TabsList>

          <TabsContent value="quotes" className="space-y-4">
            <div className="grid grid-cols-1 gap-6 xl:grid-cols-3">
              <Card className="rounded-2xl xl:col-span-1">
                <CardHeader>
                  <CardTitle>Saved Quotes</CardTitle>
                </CardHeader>
                <CardContent className="space-y-3">
                  {quotes.map((quote) => (
                    <button
                      key={quote.id}
                      onClick={() => setSelectedQuoteId(quote.id)}
                      className={`w-full rounded-2xl border p-4 text-left transition ${quote.id === selectedQuoteId ? "border-slate-900 bg-slate-100" : "border-slate-200 bg-white"}`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <div className="font-medium">{quote.quoteNumber || "Untitled Quote"}</div>
                        <Badge variant="secondary">{quote.status}</Badge>
                      </div>
                      <div className="mt-1 text-sm text-slate-500">{quote.customerName || "No customer"}</div>
                      <div className="mt-1 text-xs text-slate-400">{quote.quoteDate}</div>
                    </button>
                  ))}
                </CardContent>
              </Card>

              <Card className="rounded-2xl xl:col-span-2">
                <CardHeader>
                  <CardTitle>Quote Header</CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
                    <div><Label>Quote Number</Label><Input value={selectedQuote?.quoteNumber || ""} onChange={(e) => updateSelectedQuote({ quoteNumber: e.target.value })} /></div>
                    <div><Label>Customer</Label><Input value={selectedQuote?.customerName || ""} onChange={(e) => updateSelectedQuote({ customerName: e.target.value })} /></div>
                    <div><Label>Program</Label><Input value={selectedQuote?.programName || ""} onChange={(e) => updateSelectedQuote({ programName: e.target.value })} /></div>
                    <div><Label>Revision</Label><Input value={selectedQuote?.revision || "A"} onChange={(e) => updateSelectedQuote({ revision: e.target.value })} /></div>
                    <div><Label>Quote Date</Label><Input type="date" value={selectedQuote?.quoteDate || ""} onChange={(e) => updateSelectedQuote({ quoteDate: e.target.value })} /></div>
                    <div><Label>Estimator</Label><Input value={selectedQuote?.estimatorName || ""} onChange={(e) => updateSelectedQuote({ estimatorName: e.target.value })} /></div>
                  </div>
                  <div>
                    <Label>Notes</Label>
                    <Textarea value={selectedQuote?.notes || ""} onChange={(e) => updateSelectedQuote({ notes: e.target.value })} rows={3} />
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>

          <TabsContent value="calculator" className="space-y-4">
            <div className="flex items-center justify-between gap-4">
              <div>
                <h2 className="text-xl font-semibold">Quote Line Items</h2>
                <p className="text-sm text-slate-500">
                  Each line pulls defaults from your global settings and calculates cost automatically.
                </p>
              </div>
              <Button onClick={addItem} className="rounded-2xl">
                <Plus className="mr-2 h-4 w-4" />
                Add Line Item
              </Button>
            </div>

            {(selectedQuote?.items || []).map((item) => (
              <QuoteItemEditor
                key={item.id}
                item={item}
                onChange={(next) => updateItem(item.id, next)}
                onDelete={() => deleteItem(item.id)}
                materials={materials}
                coatings={coatings}
                workCenters={workCenters}
                complexities={complexities}
              />
            ))}

            <Card className="rounded-2xl border-slate-200 shadow-sm">
              <CardHeader>
                <CardTitle className="flex items-center gap-2"><Package className="h-5 w-5" />Quote Summary</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="overflow-auto">
                  <Table>
                    <TableHeader>
                      <TableRow>
                        <TableHead>Line</TableHead>
                        <TableHead>Part Number</TableHead>
                        <TableHead>Description</TableHead>
                        <TableHead>Qty</TableHead>
                        <TableHead>Type</TableHead>
                        <TableHead>Unit Cost</TableHead>
                        <TableHead>Extended Cost</TableHead>
                      </TableRow>
                    </TableHeader>
                    <TableBody>
                      {(selectedQuote?.items || []).map((item) => {
                        const cost = calcItemCost(item, materials, coatings, workCenters, complexities);
                        return (
                          <TableRow key={item.id}>
                            <TableCell>{item.lineNumber}</TableCell>
                            <TableCell>{item.partNumber}</TableCell>
                            <TableCell>{item.description}</TableCell>
                            <TableCell>{item.quantity}</TableCell>
                            <TableCell>{item.itemType}</TableCell>
                            <TableCell>{money(cost.unitCost)}</TableCell>
                            <TableCell>{money(cost.extendedCost)}</TableCell>
                          </TableRow>
                        );
                      })}
                    </TableBody>
                  </Table>
                </div>

                <div className="mt-6 flex justify-end">
                  <Card className="w-full max-w-sm rounded-2xl bg-slate-900 text-white">
                    <CardContent className="space-y-2 p-5">
                      <div className="flex justify-between"><span className="text-slate-300">Average Unit</span><span>{money(quoteTotals.unitAverage)}</span></div>
                      <div className="flex justify-between text-xl font-semibold"><span>Total Quote Cost</span><span>{money(quoteTotals.total)}</span></div>
                    </CardContent>
                  </Card>
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="settings" className="space-y-6">
            <EditableTable
              title="Materials"
              rows={materials}
              onChange={setMaterials}
              columns={[
                { key: "name", label: "Name" },
                { key: "type", label: "Type" },
                { key: "costPerUnit", label: "Cost / Unit", type: "number" },
                { key: "unit", label: "Unit" },
                { key: "scrapFactor", label: "Scrap %", type: "number" },
              ]}
            />
            <EditableTable
              title="Coatings"
              rows={coatings}
              onChange={setCoatings}
              columns={[
                { key: "name", label: "Name" },
                { key: "costType", label: "Cost Type" },
                { key: "costPerPart", label: "Cost / Part", type: "number" },
                { key: "lotCharge", label: "Lot Charge", type: "number" },
              ]}
            />
            <EditableTable
              title="Work Centers"
              rows={workCenters}
              onChange={setWorkCenters}
              columns={[
                { key: "name", label: "Name" },
                { key: "laborRate", label: "Labor / Hr", type: "number" },
                { key: "machineRate", label: "Machine / Hr", type: "number" },
                { key: "overheadRate", label: "Overhead / Hr", type: "number" },
                { key: "defaultSetupMinutes", label: "Default Setup Min", type: "number" },
              ]}
            />
            <EditableTable
              title="Complexity Rules"
              rows={complexities}
              onChange={setComplexities}
              columns={[
                { key: "name", label: "Name" },
                { key: "setupAddMinutes", label: "Setup Add Min", type: "number" },
                { key: "runAddMinutes", label: "Run Add Min", type: "number" },
                { key: "multiplier", label: "Multiplier", type: "number" },
              ]}
            />
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
