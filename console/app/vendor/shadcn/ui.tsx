/* shadcn/ui component APIs/variants (MIT, shadcn-ui/ui), owned copied code
   adapted to NX plain-CSS tokens: no Tailwind runtime, no CDN, CSP-safe.
   data-slot attributes follow upstream shadcn conventions. */
import React from 'react'
const cx=(...a:any[])=>a.filter(Boolean).join(' ')
export function buttonVariants(o:any={}){return cx('ui-button','ui-button-'+(o.variant||'default'),'ui-button-'+(o.size||'default'),o.className)}
export function Button({variant,size,className,...p}:any){return <button data-slot="button" data-variant={variant||'default'} data-size={size||'default'} className={buttonVariants({variant,size,className})} {...p}/>}
export function badgeVariants(o:any={}){return cx('ui-badge','ui-badge-'+(o.variant||'default'),o.className)}
export function Badge({variant,className,...p}:any){return <span data-slot="badge" data-variant={variant||'default'} className={badgeVariants({variant,className})} {...p}/>}
export function Card({className,...p}:any){return <div data-slot="card" className={cx('ui-card',className)} {...p}/>}
export function CardHeader({className,...p}:any){return <div data-slot="card-header" className={cx('ui-card-header',className)} {...p}/>}
export function CardTitle({className,...p}:any){return <div data-slot="card-title" className={cx('ui-card-title',className)} {...p}/>}
export function CardDescription({className,...p}:any){return <div data-slot="card-description" className={cx('ui-card-description',className)} {...p}/>}
export function CardContent({className,...p}:any){return <div data-slot="card-content" className={cx('ui-card-content',className)} {...p}/>}
export function CardFooter({className,...p}:any){return <div data-slot="card-footer" className={cx('ui-card-footer',className)} {...p}/>}
export function Input({className,type,...p}:any){return <input data-slot="input" type={type} className={cx('ui-input',className)} {...p}/>}
export function Separator({className,orientation='horizontal',...p}:any){return <div data-slot="separator" data-orientation={orientation} role="separator" className={cx('ui-separator','ui-separator-'+orientation,className)} {...p}/>}
export function Skeleton({className,...p}:any){return <div data-slot="skeleton" className={cx('ui-skeleton',className)} {...p}/>}
export function Alert({className,variant,...p}:any){return <div data-slot="alert" role="alert" data-variant={variant||'default'} className={cx('ui-alert',variant==='destructive'?'ui-alert-destructive':'',className)} {...p}/>}
export function AlertTitle({className,...p}:any){return <div data-slot="alert-title" className={cx('ui-alert-title',className)} {...p}/>}
export function AlertDescription({className,...p}:any){return <div data-slot="alert-description" className={cx('ui-alert-description',className)} {...p}/>}
export function Table({className,...p}:any){return <div data-slot="table-container" className="ui-table-container"><table data-slot="table" className={cx('ui-table',className)} {...p}/></div>}
export function TableHeader({className,...p}:any){return <thead data-slot="table-header" className={cx('ui-table-header',className)} {...p}/>}
export function TableBody({className,...p}:any){return <tbody data-slot="table-body" className={cx('ui-table-body',className)} {...p}/>}
export function TableRow({className,...p}:any){return <tr data-slot="table-row" className={cx('ui-table-row',className)} {...p}/>}
export function TableHead({className,...p}:any){return <th data-slot="table-head" className={cx('ui-table-head',className)} {...p}/>}
export function TableCell({className,...p}:any){return <td data-slot="table-cell" className={cx('ui-table-cell',className)} {...p}/>}
