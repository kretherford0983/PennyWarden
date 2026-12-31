/** 2.7.0 (#683): a user guide page in a dialog on the setup screens, before anyone can sign in (the guide is bundled,
 *  so Help's own page isn't needed). Loaded only when opened. */
import { Modal } from "../components";
import { pageOf, pageText } from "../helpDocs";
import { renderMarkdown } from "./Help";

export default function SetupGuide({ chapter, page, onClose }: { chapter: string; page: string; onClose: () => void }) {
  const p = pageOf(chapter, page);
  const md = pageText(chapter, page) || "";
  return (
    <Modal title={p?.page.title || "Help"} onClose={onClose} wide>
      <div className="help-page" data-testid="setup-guide">{renderMarkdown(md, `docs/guide/${chapter}/${page}.md`)}</div>
    </Modal>
  );
}
