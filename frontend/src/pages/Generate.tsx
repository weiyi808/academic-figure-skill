import { useEffect, useState, useRef, useCallback } from 'react';
import { Card, CardContent, CardDescription, CardFooter, CardHeader, CardTitle } from '../components/ui/card';
import { Button } from '../components/ui/button';
import { Textarea } from '../components/ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../components/ui/select';
import { ScrollArea } from '../components/ui/scroll-area';
import { Loader2, Wand2, Image as ImageIcon, Download, AlertCircle, FileDown, Copy, Check } from 'lucide-react';
import api from '../lib/api';
import { fetchAuthedBlob, triggerBrowserDownload } from '../lib/blob';
import { getApiErrorMessage } from '../lib/apiError';

export function Generate() {
   const [prompt, setPrompt] = useState('');
   const [aspectRatio, setAspectRatio] = useState('16:9');
   const [isGenerating, setIsGenerating] = useState(false);
   const [error, setError] = useState<string | null>(null);
   const [resultImage, setResultImage] = useState<{ url: string; filename: string; status: 'pending' | 'completed' | 'failed'; imageId?: string } | null>(null);
   const [nanoBananaPrompt, setNanoBananaPrompt] = useState<string | null>(null);
   /** True once GET /images/:id/status returns final_prompt_sent (download TXT safe). */
   const [nanoPromptFromServer, setNanoPromptFromServer] = useState(false);
   const [nanoPromptCopied, setNanoPromptCopied] = useState(false);
   const pollTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
   const blobUrlRef = useRef<string | null>(null);

   useEffect(() => {
      return () => {
         if (blobUrlRef.current) {
            URL.revokeObjectURL(blobUrlRef.current);
            blobUrlRef.current = null;
         }
      };
   }, []);

   const stopPolling = useCallback(() => {
      if (pollTimerRef.current) {
         clearTimeout(pollTimerRef.current);
         pollTimerRef.current = null;
      }
   }, []);

   const pollStatus = useCallback(async (imageId: string) => {
      try {
         const statusRes = await api.get(`/images/${imageId}/status`);
         const status = statusRes.data.generation_status;
         const sent = statusRes.data.final_prompt_sent as string | undefined;
         if (sent) {
            setNanoBananaPrompt(sent);
            setNanoPromptFromServer(true);
         }

         if (status === 'completed') {
            const { blob, ext } = await fetchAuthedBlob(`/images/${imageId}/download`);
            const filename = `academic-figure.${ext}`;
            const blobUrl = URL.createObjectURL(blob);

            if (blobUrlRef.current) URL.revokeObjectURL(blobUrlRef.current);
            blobUrlRef.current = blobUrl;

            setResultImage({
               url: blobUrl,
               filename,
               status: 'completed',
               imageId,
            });
            setIsGenerating(false);
         } else if (status === 'failed') {
            setResultImage({ url: '', filename: 'academic-figure.png', status: 'failed', imageId });
            setError(statusRes.data.generation_error || '图片生成失败，请稍后重试');
            setIsGenerating(false);
         } else {
            pollTimerRef.current = setTimeout(() => pollStatus(imageId), 3000);
         }
      } catch {
         setError('查询生成状态失败');
         setIsGenerating(false);
      }
   }, []);

   const handleGenerate = async () => {
      if (!prompt.trim()) return;
      stopPolling();
      setIsGenerating(true);
      setResultImage({ url: '', filename: 'academic-figure.png', status: 'pending', imageId: undefined });
      setNanoBananaPrompt(null);
      setNanoPromptFromServer(false);
      setNanoPromptCopied(false);
      setError(null);

      try {
         const response = await api.post('/images/generate-direct', {
            prompt,
            aspect_ratio: aspectRatio,
         });

         const imageId = response.data.id as string;
         setResultImage({ url: '', filename: 'academic-figure.png', status: 'pending', imageId });
         pollTimerRef.current = setTimeout(() => pollStatus(imageId), 3000);
      } catch (e: any) {
         console.error(e);
         const msg = getApiErrorMessage(e, '请求失败，请检查网络连接');
         setError(msg);
         setResultImage(null);
         setIsGenerating(false);
      }
   };

   return (
      <div className="max-w-4xl mx-auto space-y-6">
         <div>
            <h1 className="text-3xl font-bold tracking-tight">直接生成模式</h1>
            <p className="text-muted-foreground mt-1">跳过文档解析环节，直接输入您的需求即刻生成学术配图。</p>
         </div>

         {error && (
            <div className="flex items-center gap-2 p-3 rounded-md bg-destructive/10 text-destructive text-sm">
               <AlertCircle className="h-4 w-4 shrink-0" />
               <span>{error}</span>
            </div>
         )}

         <div className="grid md:grid-cols-2 gap-6">
            <div className="space-y-6">
               <Card>
                  <CardHeader>
                     <CardTitle>配图描述</CardTitle>
                     <CardDescription>用文字详细描述您想要生成的论文配图。</CardDescription>
                  </CardHeader>
                  <CardContent>
                     <Textarea
                        placeholder="例如：绘制一个基于Transformer的跨模态融合架构图。包含两个分支：视觉编码器和文本编码器，它们在中间层通过自注意力机制进行跨模态交互，最后输出分类结果..."
                        className="min-h-[200px]"
                        value={prompt}
                        onChange={e => setPrompt(e.target.value)}
                     />
                  </CardContent>
                  <CardFooter className="flex items-center justify-end gap-3 flex-wrap border-t p-4">
                     <Select value={aspectRatio} onValueChange={setAspectRatio}>
                        <SelectTrigger className="w-[120px]">
                           <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                           <SelectItem value="16:9">16:9 宽屏</SelectItem>
                           <SelectItem value="4:3">4:3 标准</SelectItem>
                           <SelectItem value="1:1">1:1 方形</SelectItem>
                        </SelectContent>
                     </Select>
                     <Button onClick={handleGenerate} disabled={isGenerating || !prompt.trim()}>
                        {isGenerating ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : <Wand2 className="w-4 h-4 mr-2" />}
                        {isGenerating ? '生成中...' : '生成配图'}
                     </Button>
                  </CardFooter>
               </Card>
            </div>

            <div className="space-y-6">
               <Card className="h-full min-h-[400px] flex flex-col">
                  <CardHeader>
                     <CardTitle>生成预览</CardTitle>
                     <CardDescription>您生成的配图将在此处显示。</CardDescription>
                  </CardHeader>
                  <CardContent className="flex-1 flex items-center justify-center p-6 bg-muted/10 border-t">
                     {isGenerating ? (
                        <div className="text-center">
                           <Loader2 className="h-8 w-8 animate-spin mx-auto text-muted-foreground" />
                           <p className="text-sm text-muted-foreground mt-4">AI 正在努力绘制中，请耐心等待...</p>
                        </div>
                     ) : resultImage?.status === 'completed' && resultImage.url ? (
                        <img src={resultImage.url} alt="Generated result" className="rounded shadow-md max-h-full max-w-full object-contain" />
                     ) : resultImage?.status === 'failed' ? (
                        <div className="text-center">
                           <AlertCircle className="h-12 w-12 text-destructive/50 mx-auto" />
                           <p className="text-sm text-destructive mt-4">生成失败，请修改描述后重试</p>
                        </div>
                     ) : (
                        <div className="text-center">
                           <ImageIcon className="h-12 w-12 text-muted-foreground/50 mx-auto" />
                           <p className="text-sm text-muted-foreground mt-4">暂无生成的图片内容</p>
                        </div>
                     )}
                  </CardContent>
                  {(isGenerating || resultImage) && (nanoBananaPrompt || prompt.trim()) && (
                     <div className="border-t px-4 py-3 space-y-2 bg-muted/10">
                        <div className="flex items-center justify-between gap-2 flex-wrap">
                           <span className="text-xs font-medium text-muted-foreground">配图 API 提示词（NanoBanana）</span>
                           <div className="flex items-center gap-1">
                              <Button
                                 type="button"
                                 variant="ghost"
                                 size="sm"
                                 className="h-7 text-xs"
                                 onClick={async () => {
                                    const t = (nanoBananaPrompt ?? prompt).trim();
                                    if (!t) return;
                                    try {
                                       await navigator.clipboard.writeText(t);
                                       setNanoPromptCopied(true);
                                       window.setTimeout(() => setNanoPromptCopied(false), 2000);
                                    } catch {
                                       setError('复制失败：请检查浏览器剪贴板权限');
                                    }
                                 }}
                              >
                                 {nanoPromptCopied ? (
                                    <Check className="w-3.5 h-3.5 mr-1 text-green-600" />
                                 ) : (
                                    <Copy className="w-3.5 h-3.5 mr-1" />
                                 )}
                                 {nanoPromptCopied ? '已复制' : '复制'}
                              </Button>
                              {resultImage?.imageId && nanoPromptFromServer && (
                                 <Button
                                    type="button"
                                    variant="ghost"
                                    size="sm"
                                    className="h-7 text-xs"
                                    onClick={async () => {
                                       try {
                                          const res = await api.get(`/images/${resultImage.imageId}/nanobanana-prompt`, { responseType: 'blob' });
                                          triggerBrowserDownload(res.data as Blob, `nanobanana-prompt.txt`);
                                       } catch {
                                          setError('下载提示词失败');
                                       }
                                    }}
                                 >
                                    <FileDown className="w-3.5 h-3.5 mr-1" />
                                    下载 TXT
                                 </Button>
                              )}
                           </div>
                        </div>
                        <ScrollArea className="max-h-36 rounded-md border bg-background">
                           <pre className="p-3 text-[11px] font-mono whitespace-pre-wrap break-words text-foreground/90">
                              {nanoBananaPrompt ?? prompt.trim()}
                           </pre>
                        </ScrollArea>
                        {resultImage?.status === 'pending' && !nanoPromptFromServer && (
                           <p className="text-[10px] text-muted-foreground">以下为将发送的文案预览；任务开始后后端会写入与 API 完全一致的文本。</p>
                        )}
                     </div>
                  )}
                  {resultImage?.status === 'completed' && resultImage.url && (
                     <CardFooter className="bg-muted/30 pt-4 border-t flex justify-end">
                        <Button variant="secondary" asChild>
                           <a href={resultImage.url} download={resultImage.filename} target="_blank" rel="noopener noreferrer">
                              <Download className="w-4 h-4 mr-2" />
                              下载高清原图
                           </a>
                        </Button>
                     </CardFooter>
                  )}
               </Card>
            </div>
         </div>
      </div>
   );
}
