import random
import logging
from datetime import datetime
from src.models.radio_schedule import db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RodeoNarrator:
    def __init__(self):
        # Biblioteca de narrativas de rodeio originais
        self.narratives = [
            {
                'type': 'abertura',
                'text': 'E lá vem mais um peão corajoso entrando na arena! O touro está inquieto, batendo o casco no chão...',
                'duration': 8
            },
            {
                'type': 'montaria',
                'text': 'Oito segundos de pura adrenalina! O peão se agarra firme enquanto o touro gira e pula tentando derrubá-lo!',
                'duration': 10
            },
            {
                'type': 'queda',
                'text': 'E o peão vai ao chão! Mas levanta rapidinho, acena para a galera e sai correndo da arena!',
                'duration': 7
            },
            {
                'type': 'sucesso',
                'text': 'Conseguiu! Oito segundos completos! A galera vai à loucura e o peão comemora mais uma montaria!',
                'duration': 9
            },
            {
                'type': 'ambiente',
                'text': 'A poeira sobe na arena enquanto a galera grita e bate palma. É assim que é o rodeio, pura emoção!',
                'duration': 8
            },
            {
                'type': 'tradicao',
                'text': 'Desde os tempos antigos, o homem do campo mostra sua coragem montando em touros bravos. Essa é nossa tradição!',
                'duration': 11
            },
            {
                'type': 'preparacao',
                'text': 'O peão ajusta a luva, respira fundo e se prepara. Na arena, só existe ele e o touro. Que comece a montaria!',
                'duration': 10
            },
            {
                'type': 'palhacos',
                'text': 'E os palhaços entram em ação para proteger o peão! Esses heróis da arena arriscam a vida para salvar os montadores!',
                'duration': 9
            },
            {
                'type': 'galera',
                'text': 'A galera está em pé gritando! É assim que se faz rodeio no interior, com muita emoção e tradição!',
                'duration': 8
            },
            {
                'type': 'final',
                'text': 'E assim termina mais uma noite de rodeio! Até a próxima, pessoal. Que Deus abençoe todos os peões!',
                'duration': 9
            }
        ]
        
        # Configurações por programa
        self.program_settings = {
            'manha_sertaneja': {
                'frequency': 0.3,  # 30% das músicas
                'preferred_types': ['tradicao', 'ambiente', 'preparacao']
            },
            'sertanejo_atual': {
                'frequency': 0.2,  # 20% das músicas
                'preferred_types': ['sucesso', 'galera', 'ambiente']
            },
            'final_tarde': {
                'frequency': 0.4,  # 40% das músicas
                'preferred_types': ['tradicao', 'montaria', 'ambiente', 'final']
            },
            'flashback': {
                'frequency': 0.1,  # 10% das músicas
                'preferred_types': ['ambiente', 'tradicao']
            }
        }
    
    def should_play_narrative(self, program_name):
        """Determina se deve reproduzir narrativa baseado no programa atual"""
        program_key = self._get_program_key(program_name)
        if program_key not in self.program_settings:
            return False
        
        frequency = self.program_settings[program_key]['frequency']
        return random.random() < frequency
    
    def get_narrative(self, program_name):
        """Retorna uma narrativa apropriada para o programa atual"""
        program_key = self._get_program_key(program_name)
        
        if program_key not in self.program_settings:
            return None
        
        preferred_types = self.program_settings[program_key]['preferred_types']
        
        # Filtra narrativas pelos tipos preferidos do programa
        suitable_narratives = [
            n for n in self.narratives 
            if n['type'] in preferred_types
        ]
        
        if not suitable_narratives:
            suitable_narratives = self.narratives
        
        selected = random.choice(suitable_narratives)
        
        logger.info(f"Narrativa selecionada: {selected['type']} para programa {program_name}")
        
        return {
            'text': selected['text'],
            'type': selected['type'],
            'duration': selected['duration'],
            'timestamp': datetime.now().isoformat()
        }
    
    def _get_program_key(self, program_name):
        """Converte nome do programa para chave de configuração"""
        program_map = {
            'Manhã Sertaneja': 'manha_sertaneja',
            'Sertanejo Atual': 'sertanejo_atual',
            'Final de Tarde': 'final_tarde',
            'Flashback Internacional': 'flashback'
        }
        return program_map.get(program_name, 'manha_sertaneja')
    
    def get_narrative_for_time(self):
        """Retorna narrativa baseada no horário atual"""
        now = datetime.now()
        hour = now.hour
        
        if 6 <= hour < 12:
            program = 'Manhã Sertaneja'
        elif 12 <= hour < 18:
            program = 'Sertanejo Atual'
        elif 18 <= hour < 21:
            program = 'Final de Tarde'
        else:
            program = 'Flashback Internacional'
        
        if self.should_play_narrative(program):
            return self.get_narrative(program)
        
        return None
    
    def add_custom_narrative(self, narrative_type, text, duration):
        """Adiciona uma narrativa personalizada"""
        custom_narrative = {
            'type': narrative_type,
            'text': text,
            'duration': duration
        }
        
        self.narratives.append(custom_narrative)
        logger.info(f"Narrativa personalizada adicionada: {narrative_type}")
        
        return True
    
    def get_statistics(self):
        """Retorna estatísticas das narrativas"""
        types_count = {}
        for narrative in self.narratives:
            narrative_type = narrative['type']
            types_count[narrative_type] = types_count.get(narrative_type, 0) + 1
        
        return {
            'total_narratives': len(self.narratives),
            'types': types_count,
            'average_duration': sum(n['duration'] for n in self.narratives) / len(self.narratives)
        }

# Instância global do narrador de rodeio
rodeo_narrator = RodeoNarrator()

