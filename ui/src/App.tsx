import { Card, CardTitle, PageHeader } from '@kirocrew/app-sdk/ui'

export default function Poltergeist() {
  return (
    <>
      <PageHeader title="Friedhof" subtitle="Poltergeist – hier ruhen verlassene Repos (noch)." />
      <div className="px-6 pb-8 overflow-y-auto flex-1 min-h-0">
        <Card>
          <CardTitle>👻 Hallo Friedhof</CardTitle>
          <p className="text-sm text-muted">Das Dashboard folgt in Task 9.</p>
        </Card>
      </div>
    </>
  )
}
