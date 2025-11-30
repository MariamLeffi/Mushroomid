import torch
import torch.nn as nn
from torchvision import models

class MushroomCNN(nn.Module):
    def __init__(self, n_species, n_levels):
        super().__init__()
        backbone = models.efficientnet_b0(pretrained=True)
        backbone.classifier = nn.Identity()
        self.backbone = backbone
        n_feat = 1280  # EfficientNet-B0

        self.shared = nn.Sequential(
            nn.Linear(n_feat, 512), nn.ReLU(), nn.Dropout(0.4),
            nn.Linear(512, 256), nn.ReLU(), nn.Dropout(0.3)
        )
        self.head_species  = nn.Linear(256, n_species)
        self.head_toxicity = nn.Linear(256, 2)
        self.head_level    = nn.Linear(256, n_levels)

    def forward(self, x):
        x = self.backbone(x)
        x = self.shared(x)
        return self.head_species(x), self.head_toxicity(x), self.head_level(x)
