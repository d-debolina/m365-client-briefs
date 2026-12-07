// MIRROR: "My Oracle tasks" web part – the parts that matter (scaffold with the SPFx 1.24 generator, "No framework").
// Read-only list of the signed-in manager's pending Oracle approvals, in Arabic (RTL) or English.
import { BaseClientSideWebPart } from '@microsoft/sp-webpart-base';
import { AadHttpClient, HttpClientResponse } from '@microsoft/sp-http';
import * as strings from 'MyOracleTasksWebPartStrings';

export interface IMyOracleTasksWebPartProps { apiResource: string; apiUrl: string; }
interface ITask { number: number; title: string; category: string; priority: number; createdDate: string; detailsUrl: string; }

export default class MyOracleTasksWebPart extends BaseClientSideWebPart<IMyOracleTasksWebPartProps> {
  private client: AadHttpClient | undefined;

  protected async onInit(): Promise<void> {
    // apiResource = the API's Application ID URI, e.g. api://mirror-tasks (approved on the SharePoint "API access" page)
    this.client = await this.context.aadHttpClientFactory.getClient(this.properties.apiResource);
  }

  public async render(): Promise<void> {
    const lang = this.context.pageContext.cultureInfo.currentUICultureName; // e.g. ar-SA or en-US
    const rtl = this.context.pageContext.cultureInfo.isRightToLeft;
    this.domElement.setAttribute('dir', rtl ? 'rtl' : 'ltr');           // logical CSS does the rest
    this.domElement.innerHTML = `<p>${strings.Loading}</p>`;
    try {
      const res: HttpClientResponse = await this.client!.get(`${this.properties.apiUrl}/api/my-tasks?lang=${lang}`,
        AadHttpClient.configurations.v1);
      if (!res.ok) { this.domElement.innerHTML = `<p>${strings.Unavailable}</p>`; return; }
      const body: { count: number; tasks: ITask[] } = await res.json();
      if (body.count === 0) { this.domElement.innerHTML = `<p>${strings.NothingPending}</p>`; return; }
      const fmt = new Intl.DateTimeFormat(lang, { dateStyle: 'medium' });
      this.domElement.innerHTML = `
        <h2>${strings.Title} (${body.count})</h2>
        <ul class="mirror-tasks">${body.tasks.map(t => `
          <li>
            <a href="${encodeURI(t.detailsUrl)}" target="_blank" rel="noopener">${escapeHtml(t.title)}</a>
            <span>${escapeHtml(t.category)} · ${fmt.format(new Date(t.createdDate))}</span>
          </li>`).join('')}
        </ul>
        <p class="mirror-note">${strings.OpenInOracle}</p>`;
    } catch {
      this.domElement.innerHTML = `<p>${strings.Unavailable}</p>`;
    }
  }
}

function escapeHtml(s: string): string {
  return s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c] as string));
}

/* SCSS tip for RTL: use logical properties so one stylesheet works both ways.
.mirror-tasks li { padding-inline-start: 12px; border-inline-start: 3px solid var(--themePrimary); text-align: start; }
*/
