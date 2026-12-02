"""Fixed dialogue practice, never grades free production as a fixed string."""
class RoleSession:
    def __init__(self,record,role):
        lines=record.get('lines')
        if not isinstance(lines,list) or not lines or any(not isinstance(x,dict) or not x.get('speaker') or not isinstance(x.get('line'),str) or not x['line'].strip() for x in lines):raise ValueError('Diyalog turları bulunamadı.')
        if role not in {x['speaker'] for x in lines}:raise ValueError('Geçersiz konuşmacı.')
        self.lines=lines;self.role=role;self.index=0;self.responses=[]
    @property
    def finished(self):return self.index>=len(self.lines)
    def state(self):
        if self.finished:return {'finished':True,'current':len(self.lines),'total':len(self.lines)}
        line=self.lines[self.index];mine=line['speaker']==self.role
        return {'finished':False,'current':self.index+1,'total':len(self.lines),'speaker':line['speaker'],'mine':mine,'line':line['line']}
    def advance(self,response=''):
        if self.finished:raise ValueError('Diyalog bitti.')
        if self.state()['mine']:
            if not isinstance(response,str) or not response.strip() or len(response)>2000:raise ValueError('Kendi yanıtını yaz veya transkripti kullan.')
            self.responses.append({'turn':self.index,'text':response.strip()})
        self.index+=1
